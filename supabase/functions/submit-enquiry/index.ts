// submit-enquiry: receives the website's fuel enquiry and credit application
// forms, stores them in public.website_submissions and emails the desk.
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
// SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are provided by Supabase.

import { createClient } from "npm:@supabase/supabase-js@2";

const DEFAULT_ORIGINS = [
  "https://revolutionfuel.github.io",
  "https://www.revolutionfuel.com",
  "https://revolutionfuel.com",
  "http://localhost:8000",
  "http://127.0.0.1:8000",
];
const env = (k: string, d = "") => Deno.env.get(k) ?? d;
const list = (s: string) => s.split(",").map((x) => x.trim()).filter(Boolean);
const ORIGINS = env("ALLOWED_ORIGINS") ? list(env("ALLOWED_ORIGINS")) : DEFAULT_ORIGINS;

const MAX_BODY = 60_000;          // bytes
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
  };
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
function renderEmail(p: Payload, ref: string) {
  const c = p.contact, ctx = p.context ?? {};
  const isEnq = p.kind === "enquiry";
  // Subjects in the desk's format: "ENQUIRY: [VESSEL NAME] [PORT] [ETA]" and
  // "CREDIT APPLICATION: [VESSEL NAME]". The port is the first part of the location
  // ("Antibes, France" -> "Antibes"); the ETA is the earliest delivery date.
  // A credit application lists its yachts one per line ("name, IMO, flag"): the
  // subject names the first, and how many more.
  const port = (c.location || "").split(",")[0].trim();
  const eta = (c.date || "").replace(/^[A-Za-z]{3}, /, "");
  const yachts = (c.yacht || "").split(/\n+/).map((l) => l.split(",")[0].trim()).filter(Boolean);
  const vessel = yachts.length > 1 ? `${yachts[0]} (+${yachts.length - 1} more)` : yachts[0] || "";
  const subject = isEnq
    ? `ENQUIRY: ${[vessel, port, eta || "ETA TBC"].filter(Boolean).join(" ")}`
    : `CREDIT APPLICATION: ${vessel || c.company || c.name}`;

  const th = 'style="text-align:left;vertical-align:top;padding:4px 12px 4px 0;color:#474652;font-weight:600;width:38%"';
  const td = 'style="padding:4px 0;color:#181721;white-space:pre-wrap"';
  const h2 = 'style="font-size:16px;margin:22px 0 6px;color:#1F064F;border-bottom:2px solid #F7BF4A;padding-bottom:4px"';
  const table = (fs: Field[]) =>
    `<table style="border-collapse:collapse;width:100%;font-size:14px">${fs.map((f) =>
      `<tr><th ${th}>${esc(f.label)}</th><td ${td}>${esc(f.value)}</td></tr>`).join("")}</table>`;

  let html = `<div style="font-family:Arial,Helvetica,sans-serif;max-width:720px;color:#181721">
<p style="font-size:13px;color:#62626E;margin:0 0 4px">Website reference ${esc(ref)} &middot; sent from the website. Reply to this email to reach ${esc(c.name)}.</p>
<h1 style="font-size:20px;margin:0 0 8px;color:#1F064F">${isEnq ? "Fuel enquiry" : "Credit application"}</h1>`;
  let text = `${isEnq ? "FUEL ENQUIRY" : "CREDIT APPLICATION"} ${ref}\nReply to this email to reach ${c.name}.\n`;

  for (const s of p.sections) {
    html += `<h2 ${h2}>${esc(s.title)}</h2>${table(s.fields)}`;
    text += `\n== ${s.title} ==\n${s.fields.map((f) => `${f.label}: ${f.value}`).join("\n")}\n`;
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

async function sendEmail(p: Payload, ref: string) {
  const key = env("RESEND_API_KEY");
  if (!key) return "RESEND_API_KEY not set";
  const enquiryTo = list(env("ENQUIRY_TO", "fuel@revolutionfuel.com"));
  const to = p.kind === "credit_application" && env("CREDIT_TO") ? list(env("CREDIT_TO")) : enquiryTo;
  const { subject, html, text } = renderEmail(p, ref);
  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      from: env("MAIL_FROM", "Revolution Fuel website <website@revolutionfuel.com>"),
      to, reply_to: `${p.contact.name.replace(/[<>"]/g, "")} <${p.contact.email}>`,
      subject, html, text,
    }),
  });
  return res.ok ? null : `Resend ${res.status}: ${(await res.text()).slice(0, 500)}`;
}

// ---------- handler ----------
Deno.serve(async (req) => {
  const origin = req.headers.get("origin");
  const headers = cors(origin);
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405, headers);
  if (!origin || !ORIGINS.includes(origin)) return json({ error: "Origin not allowed" }, 403, headers);

  const raw = await req.text();
  if (raw.length > MAX_BODY) return json({ error: "Too large" }, 413, headers);
  let body: Payload;
  try { body = JSON.parse(raw); } catch { return json({ error: "Bad request" }, 400, headers); }
  if (body.kind !== "enquiry" && body.kind !== "credit_application") return json({ error: "Bad request" }, 400, headers);

  // Bots: pretend success so they don't retry, but store nothing.
  if (clean(body.website) || (Number(body.elapsedMs) || 0) < MIN_FILL_MS) {
    return json({ ok: true, reference: reference(body.kind) }, 200, headers);
  }

  const p = sanitise(body);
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

  let mailError: string | null;
  try { mailError = await sendEmail(p, ref); } catch (e) { mailError = String(e).slice(0, 500); }
  await db.from("website_submissions")
    .update(mailError ? { email_error: mailError } : { email_sent_at: new Date().toISOString() })
    .eq("id", id);
  if (mailError) console.error(ref, mailError);

  return json({ ok: true, reference: ref }, 200, headers);
});
