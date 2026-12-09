-- Run from ATDM_Project2 (parent of the repository), not from inside psql.
-- Original file: datasets/real/manufacturing.csv
-- Designed for a fresh database; will stop if the table already exists.
\set ON_ERROR_STOP on
\timing on
BEGIN;
CREATE TABLE public.manufacturing_staging (
    datetime TIMESTAMP NOT NULL,
    m1 DOUBLE PRECISION, m2 DOUBLE PRECISION, m3 DOUBLE PRECISION,
    m4 DOUBLE PRECISION, m5 DOUBLE PRECISION, m6 DOUBLE PRECISION,
    m7 DOUBLE PRECISION
);
\copy public.manufacturing_staging FROM 'datasets/real/manufacturing.csv' WITH (FORMAT CSV, HEADER TRUE)
CREATE TABLE public.manufacturing (
    ts TIMESTAMP NOT NULL,
    measure TEXT NOT NULL,
    value DOUBLE PRECISION
);
INSERT INTO public.manufacturing (ts, measure, value)
SELECT datetime, '2', m2 FROM public.manufacturing_staging;
CREATE INDEX idx_manufacturing_measure_ts ON public.manufacturing (measure, ts);
ANALYZE public.manufacturing;
DO $$
BEGIN
    IF (SELECT count(*) FROM public.manufacturing) <> 400000 THEN
        RAISE EXCEPTION 'Unexpected record count; expected 400000';
    END IF;
END $$;
COMMIT;
SELECT COUNT(*), MIN(ts), MAX(ts) FROM public.manufacturing;
SELECT pg_size_pretty(pg_total_relation_size('public.manufacturing'));
