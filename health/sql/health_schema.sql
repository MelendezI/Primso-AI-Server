--
-- PostgreSQL database dump
--

\restrict yBz603x5xbz5XmKdmEg2uFBQspOm1xLaV5nOo5LOqFRKsUZJSmvFtGGBa4Gnwkr

-- Dumped from database version 16.15 (Debian 16.15-1.pgdg13+2)
-- Dumped by pg_dump version 16.15 (Debian 16.15-1.pgdg13+2)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: ai; Type: SCHEMA; Schema: -; Owner: prismo
--

CREATE SCHEMA ai;


ALTER SCHEMA ai OWNER TO prismo;

--
-- Name: analytics; Type: SCHEMA; Schema: -; Owner: prismo
--

CREATE SCHEMA analytics;


ALTER SCHEMA analytics OWNER TO prismo;

--
-- Name: audit; Type: SCHEMA; Schema: -; Owner: prismo
--

CREATE SCHEMA audit;


ALTER SCHEMA audit OWNER TO prismo;

--
-- Name: core; Type: SCHEMA; Schema: -; Owner: prismo
--

CREATE SCHEMA core;


ALTER SCHEMA core OWNER TO prismo;

--
-- Name: raw; Type: SCHEMA; Schema: -; Owner: prismo
--

CREATE SCHEMA raw;


ALTER SCHEMA raw OWNER TO prismo;

--
-- Name: reference; Type: SCHEMA; Schema: -; Owner: prismo
--

CREATE SCHEMA reference;


ALTER SCHEMA reference OWNER TO prismo;

--
-- Name: synthetic; Type: SCHEMA; Schema: -; Owner: prismo
--

CREATE SCHEMA synthetic;


ALTER SCHEMA synthetic OWNER TO prismo;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: analysis_notes; Type: TABLE; Schema: ai; Owner: prismo
--

CREATE TABLE ai.analysis_notes (
    note_id bigint NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    analysis_type text,
    period_start timestamp with time zone,
    period_end timestamp with time zone,
    title text,
    summary text,
    details jsonb,
    model_name text,
    agent_name text
);


ALTER TABLE ai.analysis_notes OWNER TO prismo;

--
-- Name: analysis_notes_note_id_seq; Type: SEQUENCE; Schema: ai; Owner: prismo
--

CREATE SEQUENCE ai.analysis_notes_note_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE ai.analysis_notes_note_id_seq OWNER TO prismo;

--
-- Name: analysis_notes_note_id_seq; Type: SEQUENCE OWNED BY; Schema: ai; Owner: prismo
--

ALTER SEQUENCE ai.analysis_notes_note_id_seq OWNED BY ai.analysis_notes.note_id;


--
-- Name: daily_glucose_metrics; Type: TABLE; Schema: analytics; Owner: prismo
--

CREATE TABLE analytics.daily_glucose_metrics (
    metric_date date NOT NULL,
    reading_count integer NOT NULL,
    mean_glucose numeric(6,2),
    median_glucose numeric(6,2),
    min_glucose numeric(6,2),
    max_glucose numeric(6,2),
    stddev_glucose numeric(6,2),
    time_in_range_pct numeric(5,2),
    time_below_range_pct numeric(5,2),
    time_above_range_pct numeric(5,2),
    calculated_at timestamp with time zone DEFAULT now() NOT NULL,
    numeric_reading_count integer,
    high_state_count integer DEFAULT 0 NOT NULL,
    low_state_count integer DEFAULT 0 NOT NULL
);


ALTER TABLE analytics.daily_glucose_metrics OWNER TO prismo;

--
-- Name: dark_intervals; Type: TABLE; Schema: analytics; Owner: prismo
--

CREATE TABLE analytics.dark_intervals (
    dark_interval_id bigint NOT NULL,
    started_at timestamp with time zone NOT NULL,
    ended_at timestamp with time zone NOT NULL,
    gap_reason text,
    preceding_observation_id bigint,
    following_observation_id bigint,
    meter_evidence_count integer DEFAULT 0 NOT NULL,
    pump_event_count integer DEFAULT 0 NOT NULL,
    detection_method text,
    detector_version text,
    status text DEFAULT 'detected'::text NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT dark_intervals_check CHECK ((ended_at > started_at))
);


ALTER TABLE analytics.dark_intervals OWNER TO prismo;

--
-- Name: dark_intervals_dark_interval_id_seq; Type: SEQUENCE; Schema: analytics; Owner: prismo
--

CREATE SEQUENCE analytics.dark_intervals_dark_interval_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE analytics.dark_intervals_dark_interval_id_seq OWNER TO prismo;

--
-- Name: dark_intervals_dark_interval_id_seq; Type: SEQUENCE OWNED BY; Schema: analytics; Owner: prismo
--

ALTER SEQUENCE analytics.dark_intervals_dark_interval_id_seq OWNED BY analytics.dark_intervals.dark_interval_id;


--
-- Name: glucose_observations; Type: TABLE; Schema: core; Owner: prismo
--

CREATE TABLE core.glucose_observations (
    observation_id bigint NOT NULL,
    recorded_at timestamp with time zone NOT NULL,
    glucose_mg_dl numeric(6,2),
    display_value text,
    observation_type text NOT NULL,
    source_vendor text,
    source_system text NOT NULL,
    source_device_id text,
    source_record_id text,
    range_status text,
    quality_status text,
    raw_source_table text,
    raw_source_record_id bigint,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT glucose_observations_check CHECK (((glucose_mg_dl IS NOT NULL) OR (display_value IS NOT NULL)))
);


ALTER TABLE core.glucose_observations OWNER TO prismo;

--
-- Name: glucose_observations_observation_id_seq; Type: SEQUENCE; Schema: core; Owner: prismo
--

CREATE SEQUENCE core.glucose_observations_observation_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE core.glucose_observations_observation_id_seq OWNER TO prismo;

--
-- Name: glucose_observations_observation_id_seq; Type: SEQUENCE OWNED BY; Schema: core; Owner: prismo
--

ALTER SEQUENCE core.glucose_observations_observation_id_seq OWNED BY core.glucose_observations.observation_id;


--
-- Name: glucose_readings_v1; Type: TABLE; Schema: core; Owner: prismo
--

CREATE TABLE core.glucose_readings_v1 (
    reading_id bigint NOT NULL,
    source text NOT NULL,
    source_record_id text,
    recorded_at timestamp with time zone NOT NULL,
    glucose_mg_dl numeric(6,2) NOT NULL,
    trend text,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE core.glucose_readings_v1 OWNER TO prismo;

--
-- Name: glucose_readings_reading_id_seq; Type: SEQUENCE; Schema: core; Owner: prismo
--

CREATE SEQUENCE core.glucose_readings_reading_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE core.glucose_readings_reading_id_seq OWNER TO prismo;

--
-- Name: glucose_readings_reading_id_seq; Type: SEQUENCE OWNED BY; Schema: core; Owner: prismo
--

ALTER SEQUENCE core.glucose_readings_reading_id_seq OWNED BY core.glucose_readings_v1.reading_id;


--
-- Name: cgm_readings; Type: TABLE; Schema: raw; Owner: prismo
--

CREATE TABLE raw.cgm_readings (
    raw_id bigint NOT NULL,
    batch_id bigint,
    source text NOT NULL,
    source_record_id text,
    recorded_at timestamp with time zone NOT NULL,
    glucose_mg_dl numeric(6,2),
    trend text,
    raw_payload jsonb,
    imported_at timestamp with time zone DEFAULT now() NOT NULL,
    glucose_display_value text,
    range_status text,
    source_device_id text,
    transmitter_time bigint
);


ALTER TABLE raw.cgm_readings OWNER TO prismo;

--
-- Name: cgm_readings_raw_id_seq; Type: SEQUENCE; Schema: raw; Owner: prismo
--

CREATE SEQUENCE raw.cgm_readings_raw_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE raw.cgm_readings_raw_id_seq OWNER TO prismo;

--
-- Name: cgm_readings_raw_id_seq; Type: SEQUENCE OWNED BY; Schema: raw; Owner: prismo
--

ALTER SEQUENCE raw.cgm_readings_raw_id_seq OWNED BY raw.cgm_readings.raw_id;


--
-- Name: dexcom_records; Type: TABLE; Schema: raw; Owner: prismo
--

CREATE TABLE raw.dexcom_records (
    dexcom_record_id bigint NOT NULL,
    batch_id bigint NOT NULL,
    source_row_index integer NOT NULL,
    recorded_at timestamp with time zone,
    event_type text,
    event_subtype text,
    patient_info text,
    device_info text,
    source_device_id text,
    glucose_value_raw text,
    insulin_value_u numeric(10,4),
    carb_value_grams numeric(10,2),
    duration interval,
    glucose_rate_change numeric(10,4),
    transmitter_time bigint,
    transmitter_id text,
    raw_payload jsonb NOT NULL,
    imported_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE raw.dexcom_records OWNER TO prismo;

--
-- Name: dexcom_records_dexcom_record_id_seq; Type: SEQUENCE; Schema: raw; Owner: prismo
--

CREATE SEQUENCE raw.dexcom_records_dexcom_record_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE raw.dexcom_records_dexcom_record_id_seq OWNER TO prismo;

--
-- Name: dexcom_records_dexcom_record_id_seq; Type: SEQUENCE OWNED BY; Schema: raw; Owner: prismo
--

ALTER SEQUENCE raw.dexcom_records_dexcom_record_id_seq OWNED BY raw.dexcom_records.dexcom_record_id;


--
-- Name: import_batches; Type: TABLE; Schema: raw; Owner: prismo
--

CREATE TABLE raw.import_batches (
    batch_id bigint NOT NULL,
    source_type text NOT NULL,
    source_filename text,
    imported_at timestamp with time zone DEFAULT now() NOT NULL,
    record_count integer,
    notes text,
    file_sha256 text,
    import_status text DEFAULT 'created'::text NOT NULL,
    completed_at timestamp with time zone,
    CONSTRAINT import_batches_status_check CHECK ((import_status = ANY (ARRAY['created'::text, 'processing'::text, 'completed'::text, 'failed'::text])))
);


ALTER TABLE raw.import_batches OWNER TO prismo;

--
-- Name: import_batches_batch_id_seq; Type: SEQUENCE; Schema: raw; Owner: prismo
--

CREATE SEQUENCE raw.import_batches_batch_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE raw.import_batches_batch_id_seq OWNER TO prismo;

--
-- Name: import_batches_batch_id_seq; Type: SEQUENCE OWNED BY; Schema: raw; Owner: prismo
--

ALTER SEQUENCE raw.import_batches_batch_id_seq OWNED BY raw.import_batches.batch_id;


--
-- Name: meter_readings; Type: TABLE; Schema: raw; Owner: prismo
--

CREATE TABLE raw.meter_readings (
    meter_reading_id bigint NOT NULL,
    batch_id bigint,
    source_vendor text,
    source_device text,
    source_record_id text,
    recorded_at timestamp with time zone NOT NULL,
    glucose_value numeric(6,2) NOT NULL,
    glucose_unit text DEFAULT 'mg/dL'::text NOT NULL,
    notes text,
    raw_payload jsonb,
    imported_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE raw.meter_readings OWNER TO prismo;

--
-- Name: meter_readings_meter_reading_id_seq; Type: SEQUENCE; Schema: raw; Owner: prismo
--

CREATE SEQUENCE raw.meter_readings_meter_reading_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE raw.meter_readings_meter_reading_id_seq OWNER TO prismo;

--
-- Name: meter_readings_meter_reading_id_seq; Type: SEQUENCE OWNED BY; Schema: raw; Owner: prismo
--

ALTER SEQUENCE raw.meter_readings_meter_reading_id_seq OWNED BY raw.meter_readings.meter_reading_id;


--
-- Name: event_types; Type: TABLE; Schema: reference; Owner: prismo
--

CREATE TABLE reference.event_types (
    event_type_id bigint NOT NULL,
    vendor text NOT NULL,
    source_system text,
    event_code text NOT NULL,
    category text NOT NULL,
    meaning text NOT NULL,
    is_missing_data boolean DEFAULT false NOT NULL,
    is_out_of_range boolean DEFAULT false NOT NULL,
    range_relation text,
    lower_bound_mg_dl numeric(6,2),
    upper_bound_mg_dl numeric(6,2),
    approved boolean DEFAULT false NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    updated_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE reference.event_types OWNER TO prismo;

--
-- Name: event_types_event_type_id_seq; Type: SEQUENCE; Schema: reference; Owner: prismo
--

CREATE SEQUENCE reference.event_types_event_type_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE reference.event_types_event_type_id_seq OWNER TO prismo;

--
-- Name: event_types_event_type_id_seq; Type: SEQUENCE OWNED BY; Schema: reference; Owner: prismo
--

ALTER SEQUENCE reference.event_types_event_type_id_seq OWNED BY reference.event_types.event_type_id;


--
-- Name: evidence_links; Type: TABLE; Schema: synthetic; Owner: prismo
--

CREATE TABLE synthetic.evidence_links (
    evidence_link_id bigint NOT NULL,
    estimate_id bigint NOT NULL,
    evidence_type text NOT NULL,
    source_schema text,
    source_table text,
    source_record_id bigint,
    evidence_weight numeric(6,4),
    details jsonb,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE synthetic.evidence_links OWNER TO prismo;

--
-- Name: evidence_links_evidence_link_id_seq; Type: SEQUENCE; Schema: synthetic; Owner: prismo
--

CREATE SEQUENCE synthetic.evidence_links_evidence_link_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE synthetic.evidence_links_evidence_link_id_seq OWNER TO prismo;

--
-- Name: evidence_links_evidence_link_id_seq; Type: SEQUENCE OWNED BY; Schema: synthetic; Owner: prismo
--

ALTER SEQUENCE synthetic.evidence_links_evidence_link_id_seq OWNED BY synthetic.evidence_links.evidence_link_id;


--
-- Name: glucose_estimates; Type: TABLE; Schema: synthetic; Owner: prismo
--

CREATE TABLE synthetic.glucose_estimates (
    estimate_id bigint NOT NULL,
    reconstruction_run_id bigint NOT NULL,
    estimated_at timestamp with time zone NOT NULL,
    estimated_glucose_mg_dl numeric(6,2) NOT NULL,
    confidence_score numeric(5,4),
    confidence_class text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT glucose_estimates_confidence_score_check CHECK (((confidence_score IS NULL) OR ((confidence_score >= (0)::numeric) AND (confidence_score <= (1)::numeric))))
);


ALTER TABLE synthetic.glucose_estimates OWNER TO prismo;

--
-- Name: glucose_estimates_estimate_id_seq; Type: SEQUENCE; Schema: synthetic; Owner: prismo
--

CREATE SEQUENCE synthetic.glucose_estimates_estimate_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE synthetic.glucose_estimates_estimate_id_seq OWNER TO prismo;

--
-- Name: glucose_estimates_estimate_id_seq; Type: SEQUENCE OWNED BY; Schema: synthetic; Owner: prismo
--

ALTER SEQUENCE synthetic.glucose_estimates_estimate_id_seq OWNED BY synthetic.glucose_estimates.estimate_id;


--
-- Name: reconstruction_runs; Type: TABLE; Schema: synthetic; Owner: prismo
--

CREATE TABLE synthetic.reconstruction_runs (
    reconstruction_run_id bigint NOT NULL,
    dark_interval_id bigint NOT NULL,
    method text NOT NULL,
    algorithm_version text,
    model_name text,
    parameters jsonb,
    status text DEFAULT 'created'::text NOT NULL,
    started_at timestamp with time zone,
    completed_at timestamp with time zone,
    notes text,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE synthetic.reconstruction_runs OWNER TO prismo;

--
-- Name: reconstruction_runs_reconstruction_run_id_seq; Type: SEQUENCE; Schema: synthetic; Owner: prismo
--

CREATE SEQUENCE synthetic.reconstruction_runs_reconstruction_run_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE synthetic.reconstruction_runs_reconstruction_run_id_seq OWNER TO prismo;

--
-- Name: reconstruction_runs_reconstruction_run_id_seq; Type: SEQUENCE OWNED BY; Schema: synthetic; Owner: prismo
--

ALTER SEQUENCE synthetic.reconstruction_runs_reconstruction_run_id_seq OWNED BY synthetic.reconstruction_runs.reconstruction_run_id;


--
-- Name: analysis_notes note_id; Type: DEFAULT; Schema: ai; Owner: prismo
--

ALTER TABLE ONLY ai.analysis_notes ALTER COLUMN note_id SET DEFAULT nextval('ai.analysis_notes_note_id_seq'::regclass);


--
-- Name: dark_intervals dark_interval_id; Type: DEFAULT; Schema: analytics; Owner: prismo
--

ALTER TABLE ONLY analytics.dark_intervals ALTER COLUMN dark_interval_id SET DEFAULT nextval('analytics.dark_intervals_dark_interval_id_seq'::regclass);


--
-- Name: glucose_observations observation_id; Type: DEFAULT; Schema: core; Owner: prismo
--

ALTER TABLE ONLY core.glucose_observations ALTER COLUMN observation_id SET DEFAULT nextval('core.glucose_observations_observation_id_seq'::regclass);


--
-- Name: glucose_readings_v1 reading_id; Type: DEFAULT; Schema: core; Owner: prismo
--

ALTER TABLE ONLY core.glucose_readings_v1 ALTER COLUMN reading_id SET DEFAULT nextval('core.glucose_readings_reading_id_seq'::regclass);


--
-- Name: cgm_readings raw_id; Type: DEFAULT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.cgm_readings ALTER COLUMN raw_id SET DEFAULT nextval('raw.cgm_readings_raw_id_seq'::regclass);


--
-- Name: dexcom_records dexcom_record_id; Type: DEFAULT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.dexcom_records ALTER COLUMN dexcom_record_id SET DEFAULT nextval('raw.dexcom_records_dexcom_record_id_seq'::regclass);


--
-- Name: import_batches batch_id; Type: DEFAULT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.import_batches ALTER COLUMN batch_id SET DEFAULT nextval('raw.import_batches_batch_id_seq'::regclass);


--
-- Name: meter_readings meter_reading_id; Type: DEFAULT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.meter_readings ALTER COLUMN meter_reading_id SET DEFAULT nextval('raw.meter_readings_meter_reading_id_seq'::regclass);


--
-- Name: event_types event_type_id; Type: DEFAULT; Schema: reference; Owner: prismo
--

ALTER TABLE ONLY reference.event_types ALTER COLUMN event_type_id SET DEFAULT nextval('reference.event_types_event_type_id_seq'::regclass);


--
-- Name: evidence_links evidence_link_id; Type: DEFAULT; Schema: synthetic; Owner: prismo
--

ALTER TABLE ONLY synthetic.evidence_links ALTER COLUMN evidence_link_id SET DEFAULT nextval('synthetic.evidence_links_evidence_link_id_seq'::regclass);


--
-- Name: glucose_estimates estimate_id; Type: DEFAULT; Schema: synthetic; Owner: prismo
--

ALTER TABLE ONLY synthetic.glucose_estimates ALTER COLUMN estimate_id SET DEFAULT nextval('synthetic.glucose_estimates_estimate_id_seq'::regclass);


--
-- Name: reconstruction_runs reconstruction_run_id; Type: DEFAULT; Schema: synthetic; Owner: prismo
--

ALTER TABLE ONLY synthetic.reconstruction_runs ALTER COLUMN reconstruction_run_id SET DEFAULT nextval('synthetic.reconstruction_runs_reconstruction_run_id_seq'::regclass);


--
-- Name: analysis_notes analysis_notes_pkey; Type: CONSTRAINT; Schema: ai; Owner: prismo
--

ALTER TABLE ONLY ai.analysis_notes
    ADD CONSTRAINT analysis_notes_pkey PRIMARY KEY (note_id);


--
-- Name: daily_glucose_metrics daily_glucose_metrics_pkey; Type: CONSTRAINT; Schema: analytics; Owner: prismo
--

ALTER TABLE ONLY analytics.daily_glucose_metrics
    ADD CONSTRAINT daily_glucose_metrics_pkey PRIMARY KEY (metric_date);


--
-- Name: dark_intervals dark_intervals_pkey; Type: CONSTRAINT; Schema: analytics; Owner: prismo
--

ALTER TABLE ONLY analytics.dark_intervals
    ADD CONSTRAINT dark_intervals_pkey PRIMARY KEY (dark_interval_id);


--
-- Name: glucose_observations glucose_observations_pkey; Type: CONSTRAINT; Schema: core; Owner: prismo
--

ALTER TABLE ONLY core.glucose_observations
    ADD CONSTRAINT glucose_observations_pkey PRIMARY KEY (observation_id);


--
-- Name: glucose_readings_v1 glucose_readings_pkey; Type: CONSTRAINT; Schema: core; Owner: prismo
--

ALTER TABLE ONLY core.glucose_readings_v1
    ADD CONSTRAINT glucose_readings_pkey PRIMARY KEY (reading_id);


--
-- Name: glucose_readings_v1 glucose_readings_source_source_record_id_key; Type: CONSTRAINT; Schema: core; Owner: prismo
--

ALTER TABLE ONLY core.glucose_readings_v1
    ADD CONSTRAINT glucose_readings_source_source_record_id_key UNIQUE (source, source_record_id);


--
-- Name: cgm_readings cgm_readings_pkey; Type: CONSTRAINT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.cgm_readings
    ADD CONSTRAINT cgm_readings_pkey PRIMARY KEY (raw_id);


--
-- Name: dexcom_records dexcom_records_batch_id_source_row_index_key; Type: CONSTRAINT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.dexcom_records
    ADD CONSTRAINT dexcom_records_batch_id_source_row_index_key UNIQUE (batch_id, source_row_index);


--
-- Name: dexcom_records dexcom_records_pkey; Type: CONSTRAINT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.dexcom_records
    ADD CONSTRAINT dexcom_records_pkey PRIMARY KEY (dexcom_record_id);


--
-- Name: import_batches import_batches_pkey; Type: CONSTRAINT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.import_batches
    ADD CONSTRAINT import_batches_pkey PRIMARY KEY (batch_id);


--
-- Name: meter_readings meter_readings_pkey; Type: CONSTRAINT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.meter_readings
    ADD CONSTRAINT meter_readings_pkey PRIMARY KEY (meter_reading_id);


--
-- Name: event_types event_types_pkey; Type: CONSTRAINT; Schema: reference; Owner: prismo
--

ALTER TABLE ONLY reference.event_types
    ADD CONSTRAINT event_types_pkey PRIMARY KEY (event_type_id);


--
-- Name: event_types event_types_vendor_event_code_key; Type: CONSTRAINT; Schema: reference; Owner: prismo
--

ALTER TABLE ONLY reference.event_types
    ADD CONSTRAINT event_types_vendor_event_code_key UNIQUE (vendor, event_code);


--
-- Name: evidence_links evidence_links_pkey; Type: CONSTRAINT; Schema: synthetic; Owner: prismo
--

ALTER TABLE ONLY synthetic.evidence_links
    ADD CONSTRAINT evidence_links_pkey PRIMARY KEY (evidence_link_id);


--
-- Name: glucose_estimates glucose_estimates_pkey; Type: CONSTRAINT; Schema: synthetic; Owner: prismo
--

ALTER TABLE ONLY synthetic.glucose_estimates
    ADD CONSTRAINT glucose_estimates_pkey PRIMARY KEY (estimate_id);


--
-- Name: glucose_estimates glucose_estimates_reconstruction_run_id_estimated_at_key; Type: CONSTRAINT; Schema: synthetic; Owner: prismo
--

ALTER TABLE ONLY synthetic.glucose_estimates
    ADD CONSTRAINT glucose_estimates_reconstruction_run_id_estimated_at_key UNIQUE (reconstruction_run_id, estimated_at);


--
-- Name: reconstruction_runs reconstruction_runs_pkey; Type: CONSTRAINT; Schema: synthetic; Owner: prismo
--

ALTER TABLE ONLY synthetic.reconstruction_runs
    ADD CONSTRAINT reconstruction_runs_pkey PRIMARY KEY (reconstruction_run_id);


--
-- Name: idx_glucose_observations_recorded_at; Type: INDEX; Schema: core; Owner: prismo
--

CREATE INDEX idx_glucose_observations_recorded_at ON core.glucose_observations USING btree (recorded_at);


--
-- Name: idx_glucose_observations_type; Type: INDEX; Schema: core; Owner: prismo
--

CREATE INDEX idx_glucose_observations_type ON core.glucose_observations USING btree (observation_type);


--
-- Name: idx_glucose_recorded_at; Type: INDEX; Schema: core; Owner: prismo
--

CREATE INDEX idx_glucose_recorded_at ON core.glucose_readings_v1 USING btree (recorded_at);


--
-- Name: idx_glucose_source_record_unique; Type: INDEX; Schema: core; Owner: prismo
--

CREATE UNIQUE INDEX idx_glucose_source_record_unique ON core.glucose_observations USING btree (source_system, source_record_id) WHERE (source_record_id IS NOT NULL);


--
-- Name: idx_glucose_value; Type: INDEX; Schema: core; Owner: prismo
--

CREATE INDEX idx_glucose_value ON core.glucose_readings_v1 USING btree (glucose_mg_dl);


--
-- Name: idx_cgm_source_record_unique; Type: INDEX; Schema: raw; Owner: prismo
--

CREATE UNIQUE INDEX idx_cgm_source_record_unique ON raw.cgm_readings USING btree (source, source_record_id) WHERE (source_record_id IS NOT NULL);


--
-- Name: idx_dexcom_records_batch; Type: INDEX; Schema: raw; Owner: prismo
--

CREATE INDEX idx_dexcom_records_batch ON raw.dexcom_records USING btree (batch_id);


--
-- Name: idx_dexcom_records_event_type; Type: INDEX; Schema: raw; Owner: prismo
--

CREATE INDEX idx_dexcom_records_event_type ON raw.dexcom_records USING btree (event_type);


--
-- Name: idx_dexcom_records_recorded_at; Type: INDEX; Schema: raw; Owner: prismo
--

CREATE INDEX idx_dexcom_records_recorded_at ON raw.dexcom_records USING btree (recorded_at);


--
-- Name: idx_import_batches_file_sha256; Type: INDEX; Schema: raw; Owner: prismo
--

CREATE UNIQUE INDEX idx_import_batches_file_sha256 ON raw.import_batches USING btree (file_sha256) WHERE (file_sha256 IS NOT NULL);


--
-- Name: idx_meter_readings_recorded_at; Type: INDEX; Schema: raw; Owner: prismo
--

CREATE INDEX idx_meter_readings_recorded_at ON raw.meter_readings USING btree (recorded_at);


--
-- Name: idx_raw_cgm_recorded_at; Type: INDEX; Schema: raw; Owner: prismo
--

CREATE INDEX idx_raw_cgm_recorded_at ON raw.cgm_readings USING btree (recorded_at);


--
-- Name: dark_intervals dark_intervals_following_observation_id_fkey; Type: FK CONSTRAINT; Schema: analytics; Owner: prismo
--

ALTER TABLE ONLY analytics.dark_intervals
    ADD CONSTRAINT dark_intervals_following_observation_id_fkey FOREIGN KEY (following_observation_id) REFERENCES core.glucose_observations(observation_id);


--
-- Name: dark_intervals dark_intervals_preceding_observation_id_fkey; Type: FK CONSTRAINT; Schema: analytics; Owner: prismo
--

ALTER TABLE ONLY analytics.dark_intervals
    ADD CONSTRAINT dark_intervals_preceding_observation_id_fkey FOREIGN KEY (preceding_observation_id) REFERENCES core.glucose_observations(observation_id);


--
-- Name: cgm_readings cgm_readings_batch_id_fkey; Type: FK CONSTRAINT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.cgm_readings
    ADD CONSTRAINT cgm_readings_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES raw.import_batches(batch_id);


--
-- Name: dexcom_records dexcom_records_batch_id_fkey; Type: FK CONSTRAINT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.dexcom_records
    ADD CONSTRAINT dexcom_records_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES raw.import_batches(batch_id);


--
-- Name: meter_readings meter_readings_batch_id_fkey; Type: FK CONSTRAINT; Schema: raw; Owner: prismo
--

ALTER TABLE ONLY raw.meter_readings
    ADD CONSTRAINT meter_readings_batch_id_fkey FOREIGN KEY (batch_id) REFERENCES raw.import_batches(batch_id);


--
-- Name: evidence_links evidence_links_estimate_id_fkey; Type: FK CONSTRAINT; Schema: synthetic; Owner: prismo
--

ALTER TABLE ONLY synthetic.evidence_links
    ADD CONSTRAINT evidence_links_estimate_id_fkey FOREIGN KEY (estimate_id) REFERENCES synthetic.glucose_estimates(estimate_id);


--
-- Name: glucose_estimates glucose_estimates_reconstruction_run_id_fkey; Type: FK CONSTRAINT; Schema: synthetic; Owner: prismo
--

ALTER TABLE ONLY synthetic.glucose_estimates
    ADD CONSTRAINT glucose_estimates_reconstruction_run_id_fkey FOREIGN KEY (reconstruction_run_id) REFERENCES synthetic.reconstruction_runs(reconstruction_run_id);


--
-- Name: reconstruction_runs reconstruction_runs_dark_interval_id_fkey; Type: FK CONSTRAINT; Schema: synthetic; Owner: prismo
--

ALTER TABLE ONLY synthetic.reconstruction_runs
    ADD CONSTRAINT reconstruction_runs_dark_interval_id_fkey FOREIGN KEY (dark_interval_id) REFERENCES analytics.dark_intervals(dark_interval_id);


--
-- Name: SCHEMA ai; Type: ACL; Schema: -; Owner: prismo
--

GRANT USAGE ON SCHEMA ai TO health_ai;


--
-- Name: SCHEMA analytics; Type: ACL; Schema: -; Owner: prismo
--

GRANT USAGE ON SCHEMA analytics TO health_reader;
GRANT USAGE ON SCHEMA analytics TO health_analytics;


--
-- Name: SCHEMA core; Type: ACL; Schema: -; Owner: prismo
--

GRANT USAGE ON SCHEMA core TO health_reader;
GRANT USAGE ON SCHEMA core TO health_analytics;
GRANT USAGE ON SCHEMA core TO health_normalizer;


--
-- Name: SCHEMA raw; Type: ACL; Schema: -; Owner: prismo
--

GRANT USAGE ON SCHEMA raw TO health_ingest;
GRANT USAGE ON SCHEMA raw TO health_analytics;
GRANT USAGE ON SCHEMA raw TO health_normalizer;


--
-- Name: SCHEMA reference; Type: ACL; Schema: -; Owner: prismo
--

GRANT USAGE ON SCHEMA reference TO health_ingest;
GRANT USAGE ON SCHEMA reference TO health_normalizer;
GRANT USAGE ON SCHEMA reference TO health_reader;
GRANT USAGE ON SCHEMA reference TO health_analytics;


--
-- Name: TABLE analysis_notes; Type: ACL; Schema: ai; Owner: prismo
--

GRANT SELECT,INSERT ON TABLE ai.analysis_notes TO health_ai;


--
-- Name: SEQUENCE analysis_notes_note_id_seq; Type: ACL; Schema: ai; Owner: prismo
--

GRANT SELECT,USAGE ON SEQUENCE ai.analysis_notes_note_id_seq TO health_ai;


--
-- Name: TABLE daily_glucose_metrics; Type: ACL; Schema: analytics; Owner: prismo
--

GRANT SELECT ON TABLE analytics.daily_glucose_metrics TO health_reader;
GRANT SELECT,INSERT,UPDATE ON TABLE analytics.daily_glucose_metrics TO health_analytics;


--
-- Name: TABLE dark_intervals; Type: ACL; Schema: analytics; Owner: prismo
--

GRANT SELECT ON TABLE analytics.dark_intervals TO health_reader;


--
-- Name: SEQUENCE dark_intervals_dark_interval_id_seq; Type: ACL; Schema: analytics; Owner: prismo
--

GRANT SELECT,USAGE ON SEQUENCE analytics.dark_intervals_dark_interval_id_seq TO health_analytics;


--
-- Name: TABLE glucose_observations; Type: ACL; Schema: core; Owner: prismo
--

GRANT SELECT ON TABLE core.glucose_observations TO health_reader;
GRANT SELECT,INSERT,UPDATE ON TABLE core.glucose_observations TO health_normalizer;


--
-- Name: SEQUENCE glucose_observations_observation_id_seq; Type: ACL; Schema: core; Owner: prismo
--

GRANT SELECT,USAGE ON SEQUENCE core.glucose_observations_observation_id_seq TO health_normalizer;


--
-- Name: TABLE glucose_readings_v1; Type: ACL; Schema: core; Owner: prismo
--

GRANT SELECT ON TABLE core.glucose_readings_v1 TO health_reader;
GRANT SELECT ON TABLE core.glucose_readings_v1 TO health_analytics;
GRANT SELECT,INSERT,UPDATE ON TABLE core.glucose_readings_v1 TO health_normalizer;


--
-- Name: SEQUENCE glucose_readings_reading_id_seq; Type: ACL; Schema: core; Owner: prismo
--

GRANT SELECT,USAGE ON SEQUENCE core.glucose_readings_reading_id_seq TO health_normalizer;


--
-- Name: TABLE cgm_readings; Type: ACL; Schema: raw; Owner: prismo
--

GRANT SELECT,INSERT ON TABLE raw.cgm_readings TO health_ingest;
GRANT SELECT ON TABLE raw.cgm_readings TO health_analytics;
GRANT SELECT ON TABLE raw.cgm_readings TO health_normalizer;


--
-- Name: SEQUENCE cgm_readings_raw_id_seq; Type: ACL; Schema: raw; Owner: prismo
--

GRANT SELECT,USAGE ON SEQUENCE raw.cgm_readings_raw_id_seq TO health_ingest;


--
-- Name: TABLE dexcom_records; Type: ACL; Schema: raw; Owner: prismo
--

GRANT SELECT,INSERT ON TABLE raw.dexcom_records TO health_ingest;


--
-- Name: SEQUENCE dexcom_records_dexcom_record_id_seq; Type: ACL; Schema: raw; Owner: prismo
--

GRANT SELECT,USAGE ON SEQUENCE raw.dexcom_records_dexcom_record_id_seq TO health_ingest;


--
-- Name: TABLE import_batches; Type: ACL; Schema: raw; Owner: prismo
--

GRANT SELECT,INSERT ON TABLE raw.import_batches TO health_ingest;
GRANT SELECT ON TABLE raw.import_batches TO health_analytics;
GRANT SELECT ON TABLE raw.import_batches TO health_normalizer;


--
-- Name: COLUMN import_batches.record_count; Type: ACL; Schema: raw; Owner: prismo
--

GRANT UPDATE(record_count) ON TABLE raw.import_batches TO health_ingest;


--
-- Name: COLUMN import_batches.notes; Type: ACL; Schema: raw; Owner: prismo
--

GRANT UPDATE(notes) ON TABLE raw.import_batches TO health_ingest;


--
-- Name: COLUMN import_batches.import_status; Type: ACL; Schema: raw; Owner: prismo
--

GRANT UPDATE(import_status) ON TABLE raw.import_batches TO health_ingest;


--
-- Name: COLUMN import_batches.completed_at; Type: ACL; Schema: raw; Owner: prismo
--

GRANT UPDATE(completed_at) ON TABLE raw.import_batches TO health_ingest;


--
-- Name: SEQUENCE import_batches_batch_id_seq; Type: ACL; Schema: raw; Owner: prismo
--

GRANT SELECT,USAGE ON SEQUENCE raw.import_batches_batch_id_seq TO health_ingest;


--
-- Name: TABLE meter_readings; Type: ACL; Schema: raw; Owner: prismo
--

GRANT SELECT,INSERT ON TABLE raw.meter_readings TO health_ingest;


--
-- Name: SEQUENCE meter_readings_meter_reading_id_seq; Type: ACL; Schema: raw; Owner: prismo
--

GRANT SELECT,USAGE ON SEQUENCE raw.meter_readings_meter_reading_id_seq TO health_ingest;


--
-- Name: TABLE event_types; Type: ACL; Schema: reference; Owner: prismo
--

GRANT SELECT ON TABLE reference.event_types TO health_ingest;
GRANT SELECT ON TABLE reference.event_types TO health_normalizer;
GRANT SELECT ON TABLE reference.event_types TO health_reader;
GRANT SELECT ON TABLE reference.event_types TO health_analytics;


--
-- Name: DEFAULT PRIVILEGES FOR SEQUENCES; Type: DEFAULT ACL; Schema: ai; Owner: prismo
--

ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA ai GRANT SELECT,USAGE ON SEQUENCES TO health_ai;


--
-- Name: DEFAULT PRIVILEGES FOR TABLES; Type: DEFAULT ACL; Schema: ai; Owner: prismo
--

ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA ai GRANT SELECT,INSERT ON TABLES TO health_ai;


--
-- Name: DEFAULT PRIVILEGES FOR SEQUENCES; Type: DEFAULT ACL; Schema: analytics; Owner: prismo
--

ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA analytics GRANT SELECT,USAGE ON SEQUENCES TO health_analytics;


--
-- Name: DEFAULT PRIVILEGES FOR TABLES; Type: DEFAULT ACL; Schema: analytics; Owner: prismo
--

ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA analytics GRANT SELECT ON TABLES TO health_reader;


--
-- Name: DEFAULT PRIVILEGES FOR SEQUENCES; Type: DEFAULT ACL; Schema: core; Owner: prismo
--

ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA core GRANT SELECT,USAGE ON SEQUENCES TO health_normalizer;


--
-- Name: DEFAULT PRIVILEGES FOR TABLES; Type: DEFAULT ACL; Schema: core; Owner: prismo
--

ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA core GRANT SELECT ON TABLES TO health_reader;
ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA core GRANT SELECT,INSERT,UPDATE ON TABLES TO health_normalizer;


--
-- Name: DEFAULT PRIVILEGES FOR SEQUENCES; Type: DEFAULT ACL; Schema: raw; Owner: prismo
--

ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA raw GRANT SELECT,USAGE ON SEQUENCES TO health_ingest;


--
-- Name: DEFAULT PRIVILEGES FOR TABLES; Type: DEFAULT ACL; Schema: raw; Owner: prismo
--

ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA raw GRANT SELECT,INSERT ON TABLES TO health_ingest;


--
-- Name: DEFAULT PRIVILEGES FOR TABLES; Type: DEFAULT ACL; Schema: reference; Owner: prismo
--

ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA reference GRANT SELECT ON TABLES TO health_ingest;
ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA reference GRANT SELECT ON TABLES TO health_reader;
ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA reference GRANT SELECT ON TABLES TO health_analytics;
ALTER DEFAULT PRIVILEGES FOR ROLE prismo IN SCHEMA reference GRANT SELECT ON TABLES TO health_normalizer;


--
-- PostgreSQL database dump complete
--

\unrestrict yBz603x5xbz5XmKdmEg2uFBQspOm1xLaV5nOo5LOqFRKsUZJSmvFtGGBa4Gnwkr

