-- Glossary source columns were never shown on the site; removed at John's request.
alter table public.glossary_terms drop column source, drop column source_note;
