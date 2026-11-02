-- Additive PIT provenance. Existing report_date remains the reporting-period date.
ALTER TABLE public.financial_reports_quarterly
    ADD COLUMN IF NOT EXISTS published_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS available_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS published_precision TEXT,
    ADD COLUMN IF NOT EXISTS publication_status TEXT NOT NULL DEFAULT 'UNVERIFIED',
    ADD COLUMN IF NOT EXISTS publication_source_url TEXT,
    ADD COLUMN IF NOT EXISTS publication_evidence TEXT,
    ADD COLUMN IF NOT EXISTS pdf_sha256 VARCHAR(64),
    ADD COLUMN IF NOT EXISTS payload_sha256 VARCHAR(64),
    ADD COLUMN IF NOT EXISTS version_id VARCHAR(64);

CREATE TABLE IF NOT EXISTS public.financial_report_versions (
    version_id VARCHAR(64) PRIMARY KEY,
    filing_id TEXT NOT NULL,
    stock_id VARCHAR(10) NOT NULL,
    year INTEGER NOT NULL,
    quarter SMALLINT NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    period_end_date DATE NOT NULL,
    pdf_sha256 VARCHAR(64) NOT NULL,
    payload_sha256 VARCHAR(64) NOT NULL,
    published_at TIMESTAMPTZ NOT NULL,
    available_at TIMESTAMPTZ NOT NULL,
    published_precision TEXT NOT NULL CHECK (published_precision IN ('date', 'timestamp')),
    publication_status TEXT NOT NULL CHECK (publication_status IN ('VERIFIED_OFFICIAL_PDF', 'VERIFIED_PDF_DISCLOSURE')),
    publication_source_url TEXT NOT NULL,
    publication_evidence TEXT NOT NULL,
    publication_evidence_page INTEGER,
    availability_policy TEXT NOT NULL,
    payload JSONB NOT NULL,
    ingested_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CHECK (available_at >= published_at)
);
CREATE INDEX IF NOT EXISTS idx_financial_version_availability
    ON public.financial_report_versions (stock_id, available_at, period_end_date);

-- No annual numeric/text snapshot is certified merely by its report year.
ALTER TABLE public.esg_metrics_yearly
    ADD COLUMN IF NOT EXISTS published_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS available_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS publication_status TEXT NOT NULL DEFAULT 'UNVERIFIED',
    ADD COLUMN IF NOT EXISTS source_report_year INTEGER,
    ADD COLUMN IF NOT EXISTS measurement_year INTEGER,
    ADD COLUMN IF NOT EXISTS version_id VARCHAR(64);
ALTER TABLE public.esg_addon
    ADD COLUMN IF NOT EXISTS published_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS available_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS publication_status TEXT NOT NULL DEFAULT 'UNVERIFIED',
    ADD COLUMN IF NOT EXISTS source_report_year INTEGER,
    ADD COLUMN IF NOT EXISTS measurement_year INTEGER,
    ADD COLUMN IF NOT EXISTS version_id VARCHAR(64);
ALTER TABLE public.esg_evidence_units
    ADD COLUMN IF NOT EXISTS published_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS available_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS publication_status TEXT NOT NULL DEFAULT 'UNVERIFIED',
    ADD COLUMN IF NOT EXISTS source_report_year INTEGER,
    ADD COLUMN IF NOT EXISTS measurement_year INTEGER,
    ADD COLUMN IF NOT EXISTS version_id VARCHAR(64);
