-- "Email me a copy" switched off (John, 20 Dec 2026: spam risk). Without this table the function refuses before
-- sending anything; the code that used it is removed from submit-enquiry.
drop table if exists public.checklist_copies;
