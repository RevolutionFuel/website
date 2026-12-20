// submit-enquiry: receives the website's fuel enquiry and credit application
// forms, stores them in public.website_submissions and emails the desk. Also sends the bunkering checklist's
// "Email me a copy" to the visitor (kind "checklist": nothing stored but a rate-limit row in checklist_copies).
//
// Deployed to the Revolution Fuel Website Supabase project with JWT checking off
// (the website's publishable key is not a JWT); the function does its own checks:
// allowed origins, a honeypot field, a minimum fill time, size limits and a
// per-visitor rate limit.
//
// Secrets (Supabase dashboard > Edge Functions > Secrets). None are in the repo.
//   RESEND_API_KEY   API key from resend.com (domain revolutionfuel.com verified there).
//                    Without it, submissions are still stored; email_error says why.
//   MAIL_FROM        e.g. "Revolution Fuel website <website@revolutionfuel.com>"
//   ENQUIRY_TO       comma-separated, default fuel@revolutionfuel.com
//   CREDIT_TO        comma-separated, default = ENQUIRY_TO
//   ALLOWED_ORIGINS  comma-separated; defaults below
//   WARN_TO          who is warned when an email still fails; default fuel@revolutionfuel.com
// SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are provided by Supabase.

import { createClient } from "npm:@supabase/supabase-js@2";

const DEFAULT_ORIGINS = [
  "https://revolutionfuel.github.io",
  "https://website.revolutionfuel.com",   // Cloudflare test address until launch (I2)
  "https://www.revolutionfuel.com",
  "https://revolutionfuel.com",
  "http://localhost:8000",
  "http://127.0.0.1:8000",
];
const env = (k: string, d = "") => Deno.env.get(k) ?? d;
const list = (s: string) => s.split(",").map((x) => x.trim()).filter(Boolean);
const ORIGINS = env("ALLOWED_ORIGINS") ? list(env("ALLOWED_ORIGINS")) : DEFAULT_ORIGINS;
// Forms sent from anywhere but the live site are tests (staging, the pre-launch Cloudflare address, a local
// copy): their emails say "[TEST from <address>]" at the start of the subject (John, 19 Dec 2026).
const LIVE_ORIGINS = ["https://www.revolutionfuel.com", "https://revolutionfuel.com"];

const MAX_BODY = 60_000;          // bytes, without attachments
const MAX_BODY_FILES = 12_000_000; // bytes, credit application with attachments (base64)
const MAX_FILES = 3, MAX_FILE_BYTES = 8 * 1024 * 1024; // the 8 MB is per application, in total
const BUCKET = "website-uploads";
const MAX_TEXT = 3_000;           // characters per value
const MIN_FILL_MS = 4_000;        // faster than this is a bot
const RATE_PER_HOUR = 6;

type Field = { label: string; value: string };
type Section = { title: string; fields: Field[] };
type Payload = {
  kind: "enquiry" | "credit_application";
  sections: Section[];
  contact: { name: string; email: string; company?: string; yacht?: string; location?: string; date?: string };
  context?: {
    launchedFrom?: { title?: string; url?: string; location?: string };
    locations?: { name: string; parents?: string; url?: string; views?: number; lastSeen?: string }[];
    plan?: { title?: string; url?: string; fields: Field[] };
    testFrom?: string;            // set by the function, never by the form: the address a test was sent from
  };
  attachments?: { name: string; type: string; data: string }[];   // credit application only; data is base64
  website?: string;               // honeypot: must be empty
  elapsedMs?: number;
};

function cors(origin: string | null) {
  const ok = origin && ORIGINS.includes(origin);
  return {
    "Access-Control-Allow-Origin": ok ? origin! : ORIGINS[0],
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "content-type, apikey, authorization, x-client-info",
    "Vary": "Origin",
  };
}
const json = (body: unknown, status: number, headers: Record<string, string>) =>
  new Response(JSON.stringify(body), { status, headers: { ...headers, "Content-Type": "application/json" } });

const clean = (v: unknown, max = MAX_TEXT) =>
  String(v ?? "").replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F]/g, "").trim().slice(0, max);
const esc = (s: string) =>
  s.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]!));
const EMAIL_RE = /^[^\s@<>()",;:]+@[^\s@<>()",;:]+\.[^\s@<>()",;:]{2,}$/;

function fields(arr: unknown, max = 80): Field[] {
  if (!Array.isArray(arr)) return [];
  return arr.slice(0, max)
    .map((f) => ({ label: clean(f?.label, 200), value: clean(f?.value) }))
    .filter((f) => f.label && f.value);
}

function sanitise(p: Payload): Payload {
  const ctx = p.context ?? {};
  return {
    kind: p.kind,
    sections: (Array.isArray(p.sections) ? p.sections : []).slice(0, 15)
      .map((s) => ({ title: clean(s?.title, 200), fields: fields(s?.fields) }))
      .filter((s) => s.fields.length),
    contact: {
      name: clean(p.contact?.name, 200),
      email: clean(p.contact?.email, 254).toLowerCase(),
      company: clean(p.contact?.company, 200),
      yacht: clean(p.contact?.yacht, 200),
      location: clean(p.contact?.location, 200),
      date: clean(p.contact?.date, 100),
    },
    context: {
      launchedFrom: ctx.launchedFrom ? {
        title: clean(ctx.launchedFrom.title, 300), url: clean(ctx.launchedFrom.url, 500),
        location: clean(ctx.launchedFrom.location, 300),
      } : undefined,
      locations: (Array.isArray(ctx.locations) ? ctx.locations : []).slice(0, 15).map((l) => ({
        name: clean(l?.name, 200), parents: clean(l?.parents, 300), url: clean(l?.url, 500),
        views: Math.max(1, Math.min(999, Number(l?.views) || 1)), lastSeen: clean(l?.lastSeen, 40),
      })).filter((l) => l.name),
      plan: ctx.plan ? { title: clean(ctx.plan.title, 300), url: clean(ctx.plan.url, 500), fields: fields(ctx.plan.fields, 40) } : undefined,
    },
  };
}

// ---------- attachments ----------
// Only PDF, JPEG and PNG, checked by the file's first bytes, not just its name.
type Upload = { name: string; type: string; bytes: Uint8Array; b64: string };
const SIGNATURES: [string, number[]][] = [
  ["application/pdf", [0x25, 0x50, 0x44, 0x46]],
  ["image/jpeg", [0xff, 0xd8, 0xff]],
  ["image/png", [0x89, 0x50, 0x4e, 0x47]],
];
const EXT: Record<string, string> = { "application/pdf": "pdf", "image/jpeg": "jpg", "image/png": "png" };
function readFiles(list: unknown): Upload[] | string {
  if (!Array.isArray(list) || !list.length) return [];
  if (list.length > MAX_FILES) return `Please attach no more than ${MAX_FILES} files.`;
  const out: Upload[] = [];
  let total = 0;
  for (const f of list) {
    const b64 = String(f?.data ?? "").replace(/\s/g, "");
    let bytes: Uint8Array;
    try { bytes = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0)); } catch { return "An attachment could not be read."; }
    total += bytes.length;
    if (total > MAX_FILE_BYTES) return "Attachments must be 8 MB or less in total.";
    const type = SIGNATURES.find(([, sig]) => sig.every((b, i) => bytes[i] === b))?.[0];
    if (!type) return "Attachments must be PDF, JPG or PNG files.";
    const base = clean(f?.name, 120).replace(/\.[A-Za-z0-9]{1,5}$/, "").replace(/[^A-Za-z0-9 ._-]+/g, "").trim().replace(/\s+/g, "-") || "attachment";
    out.push({ name: `${base}.${EXT[type]}`, type, bytes, b64 });
  }
  return out;
}
const sizeText = (n: number) => n >= 1048576 ? `${(n / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(n / 1024))} KB`;

function reference(kind: Payload["kind"]) {
  const d = new Date().toISOString().slice(0, 10).replaceAll("-", "");
  const alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  const rnd = crypto.getRandomValues(new Uint8Array(4));
  return `${kind === "enquiry" ? "ENQ" : "CRA"}-${d}-${[...rnd].map((b) => alphabet[b % alphabet.length]).join("")}`;
}

async function sha256(s: string) {
  const buf = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

const fmtWhen = (iso?: string) => {
  if (!iso) return "";
  const d = new Date(iso);
  return isNaN(+d) ? "" : d.toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit", timeZone: "Europe/London" });
};
const safeUrl = (u?: string) => (u && /^https?:\/\//.test(u) ? u : "");

// ---------- email ----------
// One subject for the desk's email and the visitor's copy (John, 18 Dec 2026):
// "[Vessel] [Port] Enquiry - Revolution Fuel" and "[Vessel] Credit Application - Revolution Fuel".
// The port is the first part of the location ("Antibes, France" -> "Antibes"). A credit application
// lists its yachts one per line ("name, IMO, flag"): the subject names the first, and how many more.
function subjectLine(p: Payload) {
  const test = p.context?.testFrom ? `[TEST from ${p.context.testFrom}] ` : "";
  const c = p.contact;
  const yachts = (c.yacht || "").split(/\n+/).map((l) => l.split(",")[0].trim()).filter(Boolean);
  const vessel = yachts.length > 1 ? `${yachts[0]} (+${yachts.length - 1} more)` : yachts[0] || "";
  if (p.kind === "enquiry") {
    const port = (c.location || "").split(",")[0].trim();
    return `${test}${[vessel, port, "Enquiry"].filter(Boolean).join(" ")} - Revolution Fuel`;
  }
  return `${test}${[vessel || c.company || "", "Credit Application"].filter(Boolean).join(" ")} - Revolution Fuel`;
}

function renderEmail(p: Payload, ref: string, files: Upload[] = []) {
  const ctx = p.context ?? {};
  const isEnq = p.kind === "enquiry";
  const subject = subjectLine(p);

  const th = 'style="text-align:left;vertical-align:top;padding:4px 12px 4px 0;color:#474652;font-weight:600;width:38%"';
  const td = 'style="padding:4px 0;color:#181721;white-space:pre-wrap"';
  const h2 = 'style="font-size:16px;margin:22px 0 6px;color:#1F064F;border-bottom:2px solid #F7BF4A;padding-bottom:4px"';
  const table = (fs: Field[]) =>
    `<table style="border-collapse:collapse;width:100%;font-size:14px">${fs.map((f) =>
      `<tr><th ${th}>${esc(f.label)}</th><td ${td}>${esc(f.value)}</td></tr>`).join("")}</table>`;

  let html = `<div style="font-family:Arial,Helvetica,sans-serif;max-width:720px;color:#181721">
<h1 style="font-size:20px;margin:0 0 8px;color:#1F064F">${isEnq ? "Fuel enquiry" : "Credit application"}</h1>`;
  let text = `${isEnq ? "FUEL ENQUIRY" : "CREDIT APPLICATION"}\n`;

  for (const s of p.sections) {
    html += `<h2 ${h2}>${esc(s.title)}</h2>${table(s.fields)}`;
    text += `\n== ${s.title} ==\n${s.fields.map((f) => `${f.label}: ${f.value}`).join("\n")}\n`;
  }

  if (files.length) {
    const rows: Field[] = files.map((f) => ({ label: "Certificate of Registration", value: `${f.name} (${sizeText(f.bytes.length)}), attached` }));
    html += `<h2 ${h2}>Attachments</h2>${table(rows)}`;
    text += `\n== Attachments ==\n${rows.map((r) => `${r.label}: ${r.value}`).join("\n")}\n`;
  }

  // What the website adds, after the visitor's own answers.
  const lf = ctx.launchedFrom;
  if (lf && (lf.title || lf.url)) {
    const u = safeUrl(lf.url);
    html += `<h2 ${h2}>Where the form was opened</h2><p style="font-size:14px;margin:4px 0">${
      u ? `<a href="${esc(u)}">${esc(lf.title || u)}</a>` : esc(lf.title || "")}${lf.location ? `<br><span style="color:#62626E">Location page: ${esc(lf.location)}</span>` : ""}</p>`;
    text += `\n== Where the form was opened ==\n${lf.title || ""}${u ? ` (${u})` : ""}${lf.location ? `\nLocation page: ${lf.location}` : ""}\n`;
  }
  if (ctx.locations?.length) {
    html += `<h2 ${h2}>Locations viewed on the website</h2><p style="font-size:12px;color:#62626E;margin:0 0 4px">Most recent first.</p>
<table style="border-collapse:collapse;width:100%;font-size:14px">${ctx.locations.map((l) => {
      const u = safeUrl(l.url);
      const name = u ? `<a href="${esc(u)}">${esc(l.name)}</a>` : esc(l.name);
      return `<tr><td style="padding:3px 12px 3px 0">${name}${l.parents ? `<span style="color:#62626E">, ${esc(l.parents)}</span>` : ""}</td><td style="padding:3px 0;color:#62626E;white-space:nowrap">${l.views! > 1 ? `${l.views} views, ` : ""}${esc(fmtWhen(l.lastSeen))}</td></tr>`;
    }).join("")}</table>`;
    text += `\n== Locations viewed on the website (most recent first) ==\n${ctx.locations.map((l) =>
      `- ${l.name}${l.parents ? `, ${l.parents}` : ""}${l.views! > 1 ? ` (${l.views} views)` : ""} ${fmtWhen(l.lastSeen)}`).join("\n")}\n`;
  }
  if (ctx.plan?.fields.length) {
    const u = safeUrl(ctx.plan.url);
    html += `<h2 ${h2}>${esc(ctx.plan.title || "Passage plan from the fuel calculator")}</h2>${table(ctx.plan.fields)}${
      u ? `<p style="font-size:13px;margin:6px 0"><a href="${esc(u)}">Open this plan in the calculator</a></p>` : ""}`;
    text += `\n== ${ctx.plan.title || "Passage plan from the fuel calculator"} ==\n${ctx.plan.fields.map((f) => `${f.label}: ${f.value}`).join("\n")}${u ? `\n${u}` : ""}\n`;
  }
  html += `</div>`;
  return { subject, html, text };
}

// The email comes from the website's own address (it must be on the verified
// domain), but the inbox shows the visitor's name: "Sam Taylor via Revolution
// Fuel website". Reply-To is the visitor, so replying goes straight to them.
const safeName = (n: string) => n.replace(/[<>"\\,;:@\r\n]/g, " ").replace(/\s+/g, " ").trim().slice(0, 60);
function fromHeader(name: string) {
  const configured = env("MAIL_FROM", "Revolution Fuel website <website@revolutionfuel.com>");
  const m = configured.match(/^\s*(.*?)\s*<([^>]+)>\s*$/);
  const label = m ? m[1].replace(/"/g, "") : "Revolution Fuel website";
  const address = m ? m[2] : configured.trim();
  const n = safeName(name);
  return `"${n ? `${n} via ${label}` : label}" <${address}>`;
}

async function sendEmail(p: Payload, ref: string, files: Upload[] = [], delayed = false) {
  const key = env("RESEND_API_KEY");
  if (!key) return "RESEND_API_KEY not set";
  const enquiryTo = list(env("ENQUIRY_TO", "fuel@revolutionfuel.com"));
  const to = p.kind === "credit_application" && env("CREDIT_TO") ? list(env("CREDIT_TO")) : enquiryTo;
  const mail = renderEmail(p, ref, files);
  const { html, text } = mail;
  const subject = delayed ? `[DELAYED] ${mail.subject}` : mail.subject;
  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      from: fromHeader(p.contact.name),
      to, reply_to: `${safeName(p.contact.name)} <${p.contact.email}>`,
      subject, html, text,
      ...(files.length ? { attachments: files.map((f) => ({ filename: f.name, content: f.b64 })) } : {}),
      // Website enquiries and credit applications are flagged as urgent / high
      // importance (Outlook, Apple Mail and most other mail programs show this).
      headers: { "X-Priority": "1 (Highest)", "X-MSMail-Priority": "High", "Importance": "high", "Priority": "urgent" },
    }),
  });
  return res.ok ? null : `Resend ${res.status}: ${(await res.text()).slice(0, 500)}`;
}

// ---------- the visitor's copy (G8, 18 Dec 2026) ----------
// Only what they typed into the form (John: not the pages they looked at, nor the passage plan),
// with the reference; attachments are named, not attached. Replies go to the fuel desk.
function renderCopy(p: Payload, ref: string, files: Upload[] = []) {
  const isEnq = p.kind === "enquiry";
  const first = (p.contact.name || "").split(/\s+/)[0];
  const subject = subjectLine(p);
  const intro = isEnq
    ? "Thank you for your enquiry. It is with our fuel desk, and we will reply with prices and delivery options."
    : "Thank you for your credit account application. Our accounts team will review it and reply, and may ask for supporting documents.";
  const th = 'style="text-align:left;vertical-align:top;padding:4px 12px 4px 0;color:#474652;font-weight:600;width:38%"';
  const td = 'style="padding:4px 0;color:#181721;white-space:pre-wrap"';
  const h2 = 'style="font-size:16px;margin:22px 0 6px;color:#1F064F;border-bottom:2px solid #F7BF4A;padding-bottom:4px"';
  const table = (fs: Field[]) =>
    `<table style="border-collapse:collapse;width:100%;font-size:14px">${fs.map((f) =>
      `<tr><th ${th}>${esc(f.label)}</th><td ${td}>${esc(f.value)}</td></tr>`).join("")}</table>`;
  const sections = [...p.sections];
  if (files.length) sections.push({ title: "Attachments", fields: files.map((f) => ({ label: "Certificate of Registration", value: f.name })) });
  let html = `<div style="font-family:Arial,Helvetica,sans-serif;max-width:720px;color:#181721;font-size:15px;line-height:1.5">
<p>${first ? `Dear ${esc(first)},` : "Hello,"}</p><p>${intro}</p>
<p>Your reference is <strong>${esc(ref)}</strong>. If the delivery is urgent, call us on +44 20 7383 7072 and quote it. To change anything, just reply to this email.</p>
<p style="color:#62626E;font-size:13px">A copy of what you sent us:</p>`;
  let text = `${first ? `Dear ${first},` : "Hello,"}\n\n${intro}\n\nYour reference is ${ref}. If the delivery is urgent, call us on +44 20 7383 7072 and quote it. To change anything, just reply to this email.\n\nA copy of what you sent us:\n`;
  for (const s of sections) {
    html += `<h2 ${h2}>${esc(s.title)}</h2>${table(s.fields)}`;
    text += `\n== ${s.title} ==\n${s.fields.map((f) => `${f.label}: ${f.value}`).join("\n")}\n`;
  }
  // the company signature (John, 19 Dec 2026): the same as the trade system's, one paragraph with line breaks so
  // webmail cannot add gaps between its lines; plain lines have no colour (Outlook's "Automatic")
  html += `<p style="margin:0">&nbsp;</p>
<p class="MsoNormal" style="margin:0;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;font-size:8pt;line-height:normal;"><span style="font-size:13pt;font-family:Calibri,'Calibri Light',Carlito,'Segoe UI',Arial,sans-serif;font-weight:bold;color:#1F064F;">Revolution Fuel</span><br>
<span style="font-size:9pt;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;">The trading name of Revolution Fuel (Marine) Limited</span><br>
<span style="font-size:9pt;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;">Silverstream House, 45 Fitzroy Street, London, W1T 6EB</span><br>
<span style="font-size:12pt;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;"><br></span>
<span style="font-size:12pt;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;">London Office, 24/7: +44 20 7383 7072</span><br>
<span style="font-size:12pt;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;">Email: </span><a href="mailto:fuel@revolutionfuel.com" style="font-size:12pt;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;color:#1F064F;text-decoration:underline;">fuel@revolutionfuel.com</a><br>
<span style="font-size:12pt;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;">Web: </span><a href="https://www.revolutionfuel.com" style="font-size:12pt;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;color:#1F064F;text-decoration:underline;">www.revolutionfuel.com</a><br>
<span style="font-size:12pt;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;"><br></span>
<span style="font-size:8pt;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;">Revolution Fuel (Marine) Limited: &quot;Revolution Fuel&quot; - Registered England and Wales, No: 10142387</span><br>
<span style="font-size:8pt;font-family:'Calibri Light',Calibri,Carlito,'Segoe UI',Arial,sans-serif;">This message and attachments are intended for the recipient only and contains confidential information. Disclosure or distribution is not permitted and communications received in error should be deleted</span></p></div>`;
  text += `\nRevolution Fuel
The trading name of Revolution Fuel (Marine) Limited
Silverstream House, 45 Fitzroy Street, London, W1T 6EB

London Office, 24/7: +44 20 7383 7072
Email: fuel@revolutionfuel.com
Web: www.revolutionfuel.com

Revolution Fuel (Marine) Limited: "Revolution Fuel" - Registered England and Wales, No: 10142387
This message and attachments are intended for the recipient only and contains confidential information. Disclosure or distribution is not permitted and communications received in error should be deleted
`;
  return { subject, html, text };
}

async function sendCopy(p: Payload, ref: string, files: Upload[] = []) {
  const key = env("RESEND_API_KEY");
  if (!key) return "RESEND_API_KEY not set";
  const { subject, html, text } = renderCopy(p, ref, files);
  const configured = env("MAIL_FROM", "Revolution Fuel website <website@revolutionfuel.com>");
  const address = configured.match(/<([^>]+)>/)?.[1] ?? configured.trim();
  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      from: `"Revolution Fuel" <${address}>`,
      to: [p.contact.email],
      reply_to: list(env("ENQUIRY_TO", "fuel@revolutionfuel.com"))[0],
      subject, html, text,
    }),
  });
  return res.ok ? null : `Resend ${res.status}: ${(await res.text()).slice(0, 300)}`;
}

// ---------- keeping forms for 6 years (G6, John 18 Dec 2026) ----------
// Run with the daily check: forms (and their stored attachments) older than 6 years are deleted.
const KEEP_YEARS = 6;
// deno-lint-ignore no-explicit-any
async function purgeOld(db: any) {
  const cutoff = new Date(); cutoff.setFullYear(cutoff.getFullYear() - KEEP_YEARS);
  const { data: old, error } = await db.from("website_submissions").select("id, attachments").lt("created_at", cutoff.toISOString()).limit(500);
  if (error || !old?.length) return 0;
  const paths = old.flatMap((r: { attachments: { path: string | null }[] }) => (r.attachments ?? []).map((a) => a.path).filter(Boolean));
  if (paths.length) await db.storage.from(BUCKET).remove(paths);
  await db.from("website_submissions").delete().in("id", old.map((r: { id: string }) => r.id));
  return old.length;
}

// ---------- daily check (G5, 18 Dec 2026) ----------
// The database calls this once a day (pg_cron, 07:41 UTC, POST with an x-check-token header holding the
// token kept in private.settings; migration daily_unsent_enquiry_check). It finds
// enquiries and credit applications from the last 7 days that were saved but never emailed,
// sends them again (subject marked [DELAYED], attachments from storage), and warns WARN_TO
// about any that still fail. GET ?status=unsent returns only how many are still unsent after a
// warning; a GitHub Actions job reads it each morning and turns red (GitHub emails a warning)
// if any are, so there is a second route when the mail service itself is down.
const toB64 = (b: Uint8Array) => {
  let s = "";
  for (let i = 0; i < b.length; i += 0x8000) s += String.fromCharCode(...b.subarray(i, i + 0x8000));
  return btoa(s);
};

// deno-lint-ignore no-explicit-any
async function dailyCheck(db: any) {
  const since = new Date(Date.now() - 7 * 86400_000).toISOString();
  const settled = new Date(Date.now() - 10 * 60_000).toISOString();     // leave ones still being sent alone
  const { data: rows, error } = await db.from("website_submissions")
    .select("id, reference, kind, created_at, form, context, attachments, email_error, email_retries")
    .is("email_sent_at", null).gte("created_at", since).lte("created_at", settled).order("created_at");
  if (error) throw new Error(error.message);
  const resent: string[] = [];
  const failed: { ref: string; when: string; name: string; email: string; err: string }[] = [];
  for (const r of rows ?? []) {
    const p: Payload = { kind: r.kind, sections: r.form?.sections ?? [], contact: r.form?.contact ?? { name: "", email: "" }, context: r.context ?? {} };
    const files: Upload[] = [];
    for (const a of (r.attachments ?? []) as { name: string; type: string; path: string | null }[]) {
      if (!a.path) continue;
      const { data } = await db.storage.from(BUCKET).download(a.path);
      if (data) { const bytes = new Uint8Array(await data.arrayBuffer()); files.push({ name: a.name, type: a.type, bytes, b64: toB64(bytes) }); }
    }
    let err: string | null;
    try { err = await sendEmail(p, r.reference, files, true); } catch (e) { err = String(e).slice(0, 500); }
    const tries = (r.email_retries ?? 0) + 1;
    await db.from("website_submissions")
      .update(err ? { email_error: err, email_retries: tries } : { email_sent_at: new Date().toISOString(), email_retries: tries })
      .eq("id", r.id);
    if (err) failed.push({ ref: r.reference, when: fmtWhen(r.created_at), name: p.contact.name, email: p.contact.email, err });
    else resent.push(r.reference);
  }
  let warned: string | null = null;
  if (failed.length) {
    warned = await sendWarning(failed);
    if (!warned) await db.from("website_submissions").update({ email_warned_at: new Date().toISOString() }).in("reference", failed.map((f) => f.ref));
  }
  const deleted = await purgeOld(db);
  return { checked: rows?.length ?? 0, resent, failed: failed.map((f) => f.ref), warning: failed.length ? (warned ?? "sent") : null, deleted };
}

async function sendWarning(failed: { ref: string; when: string; name: string; email: string; err: string }[]) {
  const key = env("RESEND_API_KEY");
  if (!key) return "RESEND_API_KEY not set";
  const n = failed.length;
  const subject = `WEBSITE WARNING: ${n} ${n === 1 ? "enquiry" : "enquiries"} could not be emailed`;
  const text = `The website saved ${n === 1 ? "this form" : "these forms"} but could not email ${n === 1 ? "it" : "them"} to the desk, `
    + `even after trying again today. The customer was told it had arrived, so please contact them.\n\n`
    + failed.map((f) => `${f.ref}  (${f.when})\n  ${f.name} <${f.email}>\n  Error: ${f.err}`).join("\n\n")
    + `\n\nThe full answers are kept in the website database (Supabase project "Revolution Fuel Website", table website_submissions).`;
  const html = `<div style="font-family:Arial,Helvetica,sans-serif;max-width:720px;color:#181721"><pre style="white-space:pre-wrap;font:14px/1.5 Arial,Helvetica,sans-serif">${esc(text)}</pre></div>`;
  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      from: env("MAIL_FROM", "Revolution Fuel website <website@revolutionfuel.com>"),
      to: list(env("WARN_TO", "fuel@revolutionfuel.com")), subject, text, html,
      headers: { "X-Priority": "1 (Highest)", "Importance": "high" },
    }),
  });
  return res.ok ? null : `Resend ${res.status}: ${(await res.text()).slice(0, 300)}`;
}


// ---------- the bunkering checklist's "Email me a copy" (20 Dec 2026) ----------
// The visitor's own completed checklist, sent only to the address they give. Nothing about it is stored except a
// row in checklist_copies (time and hashed IP) for the limits below. Content is limited to what the checklist page
// sends, escaped, and capped in size, so the copy cannot be used to send arbitrary mail.
const CHECKLIST_PER_HOUR = 3, CHECKLIST_PER_DAY = 150, CHECKLIST_MIN_MS = 15_000;
const CHECKLIST_PDF = "https://www.revolutionfuel.com/bunkering-checklist/revolution-fuel-yacht-bunkering-checklist.pdf";
type ChecklistPayload = { kind: "checklist"; email?: string; yacht?: string; sections?: unknown; website?: string; elapsedMs?: number };

function checklistSections(arr: unknown): Section[] {
  if (!Array.isArray(arr)) return [];
  return arr.slice(0, 16).map((s: any) => ({
    title: clean(s?.title, 80),
    fields: (Array.isArray(s?.fields) ? s.fields : []).slice(0, 40)
      .map((f: any) => ({ label: clean(f?.label, 320), value: clean(f?.value, 200) })).filter((f: Field) => f.label),
  })).filter((s) => s.title && s.fields.length);
}

function renderChecklist(yacht: string, sections: Section[], test: string) {
  const subject = `${test ? `[TEST from ${test}] ` : ""}Yacht fuel bunkering delivery checklist${yacht ? ` - ${yacht}` : ""}`;
  const th = 'style="text-align:left;vertical-align:top;padding:5px 12px 5px 0;color:#181721;font-weight:400;border-bottom:1px solid #E6E4EC"';
  const td = 'style="padding:5px 0;vertical-align:top;color:#181721;white-space:pre-wrap;border-bottom:1px solid #E6E4EC;width:34%"';
  const h2 = 'style="font-size:16px;margin:22px 0 6px;color:#1F064F;border-bottom:2px solid #F7BF4A;padding-bottom:4px"';
  const mark = (v: string) => v === "Done" ? '<strong style="color:#1F064F">&#10003; Done</strong>'
    : v === "Not ticked" ? '<span style="color:#8A8896">&#9744; Not ticked</span>' : esc(v);
  let html = `<div style="font-family:Arial,Helvetica,sans-serif;max-width:720px;color:#181721;font-size:15px;line-height:1.5">
<p>Here is the yacht fuel bunkering delivery checklist you completed on revolutionfuel.com${yacht ? ` for <strong>${esc(yacht)}</strong>` : ""}. If you did not ask for it, you can ignore this email.</p>
<p>A blank copy to print is at <a href="${CHECKLIST_PDF}" style="color:#1F064F">revolutionfuel.com</a>.</p>`;
  let text = `Here is the yacht fuel bunkering delivery checklist you completed on revolutionfuel.com${yacht ? ` for ${yacht}` : ""}. If you did not ask for it, you can ignore this email.\n\nA blank copy to print: ${CHECKLIST_PDF}\n`;
  for (const s of sections) {
    html += `<h2 ${h2}>${esc(s.title)}</h2><table style="border-collapse:collapse;width:100%;font-size:14px">${s.fields.map((f) =>
      `<tr><th ${th}>${esc(f.label)}</th><td ${td}>${mark(f.value)}</td></tr>`).join("")}</table>`;
    text += `\n== ${s.title} ==\n${s.fields.map((f) => `${f.value === "Done" ? "[x]" : f.value === "Not ticked" ? "[ ]" : ""} ${f.label}${f.value === "Done" || f.value === "Not ticked" ? "" : `: ${f.value}`}`.trim()).join("\n")}\n`;
  }
  html += `<p style="margin-top:26px;font-size:13px;color:#474652">General guidance only: follow the yacht&rsquo;s own procedures and the requirements of its flag state, the port and the delivery operator.</p>
<p style="font-size:13px;color:#474652"><strong style="color:#1F064F">Revolution Fuel</strong>, worldwide yacht fuel and superyacht bunkering. 24/7: +44 20 7383 7072 &middot; <a href="mailto:fuel@revolutionfuel.com" style="color:#1F064F">fuel@revolutionfuel.com</a> &middot; <a href="https://www.revolutionfuel.com" style="color:#1F064F">www.revolutionfuel.com</a><br>
<span style="font-size:11px">Revolution Fuel (Marine) Limited, registered in England and Wales, No. 10142387.</span></p></div>`;
  text += `\nGeneral guidance only: follow the yacht's own procedures and the requirements of its flag state, the port and the delivery operator.\n\nRevolution Fuel, worldwide yacht fuel and superyacht bunkering\n24/7: +44 20 7383 7072 | fuel@revolutionfuel.com | www.revolutionfuel.com\nRevolution Fuel (Marine) Limited, registered in England and Wales, No. 10142387.\n`;
  return { subject, html, text };
}

async function checklistCopy(req: Request, body: ChecklistPayload, origin: string, headers: Record<string, string>) {
  if (clean(body.website) || (Number(body.elapsedMs) || 0) < CHECKLIST_MIN_MS) return json({ ok: true }, 200, headers);
  const email = clean(body.email, 200);
  if (!EMAIL_RE.test(email)) return json({ error: "Please give a valid email address." }, 422, headers);
  const sections = checklistSections(body.sections);
  if (!sections.length) return json({ error: "Bad request" }, 400, headers);
  const db = createClient(env("SUPABASE_URL"), env("SUPABASE_SERVICE_ROLE_KEY"), { auth: { persistSession: false } });
  const ip = (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim();
  const ipHash = ip ? await sha256(`${env("IP_SALT", env("SUPABASE_URL"))}|${ip}`) : null;
  const day = new Date(Date.now() - 86400_000).toISOString(), hour = new Date(Date.now() - 3600_000).toISOString();
  const { count: today } = await db.from("checklist_copies").select("id", { count: "exact", head: true }).gte("created_at", day);
  if ((today ?? 0) >= CHECKLIST_PER_DAY) return json({ error: "Copies can't be sent just now. Please print the page or save it as a PDF instead." }, 429, headers);
  if (ipHash) {
    const { count } = await db.from("checklist_copies").select("id", { count: "exact", head: true }).eq("ip_hash", ipHash).gte("created_at", hour);
    if ((count ?? 0) >= CHECKLIST_PER_HOUR) return json({ error: "That's the most copies we can send in an hour. Please print the page or save it as a PDF instead." }, 429, headers);
  }
  const { error } = await db.from("checklist_copies").insert({ id: crypto.randomUUID(), ip_hash: ipHash });
  if (error) { console.error("checklist", error); return json({ error: "The copy could not be sent. Please print the page instead." }, 500, headers); }
  const key = env("RESEND_API_KEY");
  if (!key) return json({ error: "The copy could not be sent. Please print the page instead." }, 500, headers);
  const { subject, html, text } = renderChecklist(clean(body.yacht, 60).replace(/[\r\n]+/g, " "), sections, LIVE_ORIGINS.includes(origin) ? "" : new URL(origin).host);
  const configured = env("MAIL_FROM", "Revolution Fuel website <website@revolutionfuel.com>");
  const address = configured.match(/<([^>]+)>/)?.[1] ?? configured.trim();
  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({ from: `"Revolution Fuel" <${address}>`, to: [email], reply_to: list(env("ENQUIRY_TO", "fuel@revolutionfuel.com"))[0], subject, html, text }),
  });
  if (!res.ok) { console.error("checklist", res.status, (await res.text()).slice(0, 300)); return json({ error: "The copy could not be sent. Please print the page instead." }, 502, headers); }
  return json({ ok: true }, 200, headers);
}

// ---------- handler ----------
Deno.serve(async (req) => {
  const origin = req.headers.get("origin");
  const headers = cors(origin);
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers });
  // the daily check (G5): only with the database's token, which never reaches a browser
  const token = req.headers.get("x-check-token");
  if ((req.method === "POST" && token) || (req.method === "GET" && new URL(req.url).searchParams.get("status") === "unsent")) {
    const db = createClient(env("SUPABASE_URL"), env("SUPABASE_SERVICE_ROLE_KEY"), { auth: { persistSession: false } });
    if (req.method === "GET") {        // a number only: forms warned about and still unsent, last 7 days
      const { count, error } = await db.from("website_submissions").select("id", { count: "exact", head: true })
        .is("email_sent_at", null).not("email_warned_at", "is", null).gte("created_at", new Date(Date.now() - 7 * 86400_000).toISOString());
      return error ? json({ error: "unavailable" }, 500, {}) : json({ unsent: count ?? 0 }, 200, {});
    }
    const { data: ok } = await db.rpc("submissions_check_token_ok", { t: token });
    if (ok !== true) return json({ error: "Forbidden" }, 403, {});
    try { return json(await dailyCheck(db), 200, {}); } catch (e) { return json({ error: String(e).slice(0, 500) }, 500, {}); }
  }
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405, headers);
  if (!origin || !ORIGINS.includes(origin)) return json({ error: "Origin not allowed" }, 403, headers);

  const raw = await req.text();
  if (raw.length > MAX_BODY_FILES) return json({ error: "The attachments are too large. Please keep them under 8 MB." }, 413, headers);
  let body: Payload;
  try { body = JSON.parse(raw); } catch { return json({ error: "Bad request" }, 400, headers); }
  if ((body as unknown as ChecklistPayload).kind === "checklist") {
    if (raw.length > MAX_BODY) return json({ error: "Too large" }, 413, headers);
    return checklistCopy(req, body as unknown as ChecklistPayload, origin, headers);
  }
  if (body.kind !== "enquiry" && body.kind !== "credit_application") return json({ error: "Bad request" }, 400, headers);
  if (body.kind === "enquiry" && raw.length > MAX_BODY) return json({ error: "Too large" }, 413, headers);
  const files = body.kind === "credit_application" ? readFiles(body.attachments) : [];
  if (typeof files === "string") return json({ error: files }, 422, headers);
  if (body.kind === "credit_application" && raw.length - files.reduce((n, f) => n + f.b64.length, 0) > MAX_BODY) {
    return json({ error: "Too large" }, 413, headers);
  }

  // Bots: pretend success so they don't retry, but store nothing.
  if (clean(body.website) || (Number(body.elapsedMs) || 0) < MIN_FILL_MS) {
    return json({ ok: true, reference: reference(body.kind) }, 200, headers);
  }

  const p = sanitise(body);
  if (!LIVE_ORIGINS.includes(origin)) p.context = { ...(p.context ?? {}), testFrom: new URL(origin).host };
  if (!p.contact.name || !EMAIL_RE.test(p.contact.email) || !p.sections.length) {
    return json({ error: "Please give your name and a valid email address." }, 422, headers);
  }

  const db = createClient(env("SUPABASE_URL"), env("SUPABASE_SERVICE_ROLE_KEY"), { auth: { persistSession: false } });
  const ip = (req.headers.get("x-forwarded-for") ?? "").split(",")[0].trim();
  const ipHash = ip ? await sha256(`${env("IP_SALT", env("SUPABASE_URL"))}|${ip}`) : null;
  if (ipHash) {
    const since = new Date(Date.now() - 3600_000).toISOString();
    const { count } = await db.from("website_submissions").select("id", { count: "exact", head: true })
      .eq("ip_hash", ipHash).gte("created_at", since);
    if ((count ?? 0) >= RATE_PER_HOUR) {
      return json({ error: "Too many submissions. Please email fuel@revolutionfuel.com instead." }, 429, headers);
    }
  }

  const id = crypto.randomUUID();
  const ref = reference(p.kind);
  const { error } = await db.from("website_submissions").insert({
    id, reference: ref, kind: p.kind,
    form: { contact: p.contact, sections: p.sections },
    context: p.context ?? {},
    contact_email: p.contact.email,
    ip_hash: ipHash,
    user_agent: clean(req.headers.get("user-agent"), 300),
  });
  if (error) {
    console.error(error);
    return json({ error: "We could not save your form. Please email fuel@revolutionfuel.com." }, 500, headers);
  }

  // Keep a copy of each attachment in private storage, in case the email fails.
  const stored: { name: string; type: string; size: number; path: string | null }[] = [];
  for (const [i, f] of files.entries()) {
    const path = `${ref}/${i + 1}-${f.name}`;
    const { error: upErr } = await db.storage.from(BUCKET).upload(path, f.bytes, { contentType: f.type, upsert: false });
    if (upErr) console.error(ref, "upload", upErr);
    stored.push({ name: f.name, type: f.type, size: f.bytes.length, path: upErr ? null : path });
  }
  if (stored.length) await db.from("website_submissions").update({ attachments: stored }).eq("id", id);

  let mailError: string | null;
  try { mailError = await sendEmail(p, ref, files); } catch (e) { mailError = String(e).slice(0, 500); }
  await db.from("website_submissions")
    .update(mailError ? { email_error: mailError } : { email_sent_at: new Date().toISOString() })
    .eq("id", id);
  if (mailError) console.error(ref, mailError);

  // the visitor's own copy (G8): sent whatever happened to the desk's email, which the daily check retries
  let copyError: string | null;
  try { copyError = await sendCopy(p, ref, files); } catch (e) { copyError = String(e).slice(0, 300); }
  await db.from("website_submissions").update(copyError ? { copy_error: copyError } : { copy_sent_at: new Date().toISOString() }).eq("id", id);
  if (copyError) console.error(ref, "copy", copyError);

  return json({ ok: true, reference: ref }, 200, headers);
});

