-- Allow the opt-in provider tier (conservative Vietcap/CafeF consensus date) next to verified versions.
-- Provider source dates/URLs are stored as JSON text in publication_evidence; filter on publication_status
-- to keep a verified-only replay.
ALTER TABLE public.financial_report_versions
    DROP CONSTRAINT IF EXISTS financial_report_versions_publication_status_check;
ALTER TABLE public.financial_report_versions
    ADD CONSTRAINT financial_report_versions_publication_status_check
    CHECK (publication_status IN ('VERIFIED_OFFICIAL_PDF', 'VERIFIED_PDF_DISCLOSURE', 'PROVIDER_CONSENSUS'));
