// Shared Supabase client for the Revolution Fuel website.
//
// The publishable key is designed to be public: the database only allows
// SELECT for the anon role (see CLAUDE.md). NEVER put the service-role key
// or the database password in this repository.
import { createClient } from '../vendor/supabase-js-2.120.1.mjs';   // served from the site (E4); bundle: assets/vendor/README.md

export const SUPABASE_URL = 'https://rcmnlpnahbqfczudrftl.supabase.co';
export const SUPABASE_PUBLISHABLE_KEY = 'sb_publishable_nhUmGVSv6CfG5917UHUpmg_Zze-dRU1';

export const supabase = createClient(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY, {
  auth: { persistSession: false },
});

// Small helper: escape text before putting it into HTML.
export function esc(value) {
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}
