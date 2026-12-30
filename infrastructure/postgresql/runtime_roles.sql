-- Apply once, as administrator, to a dedicated database after Alembic.
-- Runtime login credentials are supplied separately by the operator.
BEGIN;
SET LOCAL search_path = pg_catalog, public;
CREATE ROLE osakard_api LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS;
CREATE ROLE osakard_etl LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT NOREPLICATION NOBYPASSRLS;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
DO $$
BEGIN
    IF current_setting('osakard.preserve_public_temp', true) = 'on' THEN
        EXECUTE format('REVOKE CREATE ON DATABASE %I FROM PUBLIC', current_database());
    ELSE
        EXECUTE format('REVOKE TEMPORARY, CREATE ON DATABASE %I FROM PUBLIC', current_database());
    END IF;
END $$;
GRANT USAGE ON SCHEMA public TO osakard_api, osakard_etl;

GRANT SELECT ON banks, credit_cards, card_versions, spending_categories, card_fees,
    waiver_rules, card_rewards, reward_categories, card_requirements, interest_rates TO osakard_api;
GRANT SELECT (source_id, source_type, publisher, title, source_url, retrieved_at, published_date)
    ON data_sources TO osakard_api;

CREATE POLICY api_read ON banks FOR SELECT TO osakard_api USING (is_active);
CREATE POLICY api_read ON credit_cards FOR SELECT TO osakard_api USING (
    is_active AND bank_id IN (SELECT bank_id FROM banks)
);
CREATE POLICY api_read ON card_versions FOR SELECT TO osakard_api USING (
    validation_status = 'published' AND published_at <= statement_timestamp()
    AND superseded_at IS NULL AND card_id IN (SELECT card_id FROM credit_cards)
    AND (effective_from IS NULL OR effective_from <= (statement_timestamp() AT TIME ZONE 'America/Lima')::date)
    AND (effective_to IS NULL OR effective_to >= (statement_timestamp() AT TIME ZONE 'America/Lima')::date)
);
CREATE POLICY api_read ON spending_categories FOR SELECT TO osakard_api USING (is_active);
DO $$
DECLARE relation text;
BEGIN
    FOREACH relation IN ARRAY ARRAY['interest_rates','card_fees','card_rewards','card_requirements'] LOOP
        EXECUTE format('CREATE POLICY api_read ON public.%I FOR SELECT TO osakard_api
            USING (version_id IN (SELECT version_id FROM public.card_versions))', relation);
    END LOOP;
END $$;
CREATE POLICY api_read ON waiver_rules FOR SELECT TO osakard_api
    USING (fee_id IN (SELECT fee_id FROM card_fees));
CREATE POLICY api_read ON reward_categories FOR SELECT TO osakard_api
    USING (reward_id IN (SELECT reward_id FROM card_rewards)
           AND category_id IN (SELECT category_id FROM spending_categories));
CREATE POLICY api_read ON data_sources FOR SELECT TO osakard_api USING (
    source_id IN (SELECT source_id FROM card_versions UNION ALL SELECT source_id FROM card_fees
        UNION ALL SELECT source_id FROM waiver_rules UNION ALL SELECT source_id FROM interest_rates
        UNION ALL SELECT source_id FROM card_rewards UNION ALL SELECT source_id FROM card_requirements)
);

-- The loader reads earlier snapshots and locks parent rows before staging changes.
DO $$
DECLARE relation text;
BEGIN
    FOREACH relation IN ARRAY ARRAY['banks','credit_cards','card_versions','data_sources','card_fees',
        'interest_rates','card_rewards','card_requirements','waiver_rules','etl_runs','data_quality_issues'] LOOP
        EXECUTE format('GRANT SELECT ON public.%I TO osakard_etl', relation);
        EXECUTE format('CREATE POLICY etl_read ON public.%I FOR SELECT TO osakard_etl USING (true)', relation);
    END LOOP;
END $$;
-- PostgreSQL requires an UPDATE privilege and matching USING policy for row locks.
-- WITH CHECK (false) prevents changing even the one lockable column.
GRANT UPDATE (bank_id) ON banks TO osakard_etl;
GRANT UPDATE (card_id) ON credit_cards TO osakard_etl;
GRANT UPDATE (version_id) ON card_versions TO osakard_etl;
CREATE POLICY etl_lock ON banks FOR UPDATE TO osakard_etl USING (is_active) WITH CHECK (false);
CREATE POLICY etl_lock ON credit_cards FOR UPDATE TO osakard_etl USING (true) WITH CHECK (false);
CREATE POLICY etl_lock ON card_versions FOR UPDATE TO osakard_etl USING (validation_status='pending') WITH CHECK (false);

GRANT INSERT (bank_id,name,slug,payment_network,card_segment,product_url,image_url,is_active)
    ON credit_cards TO osakard_etl;
CREATE POLICY etl_insert ON credit_cards FOR INSERT TO osakard_etl WITH CHECK (NOT is_active);
GRANT INSERT (source_type,publisher,title,source_url,retrieved_at,published_date,content_hash,notes)
    ON data_sources TO osakard_etl;
CREATE POLICY etl_insert ON data_sources FOR INSERT TO osakard_etl WITH CHECK (true);
GRANT INSERT (card_id,source_id,etl_run_id,version_number,effective_from,effective_to,observed_at,
    published_at,superseded_at,validation_status) ON card_versions TO osakard_etl;
CREATE POLICY etl_insert ON card_versions FOR INSERT TO osakard_etl WITH CHECK (
    validation_status='pending' AND published_at IS NULL AND superseded_at IS NULL
    AND NOT fees_verified AND NOT cashback_verified
);
GRANT INSERT (version_id,source_id,fee_type,amount,percentage_rate,currency,frequency,charge_method,
    calculation_basis,maximum_amount,conditions,source_locator) ON card_fees TO osakard_etl;
CREATE POLICY etl_insert ON card_fees FOR INSERT TO osakard_etl WITH CHECK (
    EXISTS (SELECT FROM card_versions v WHERE v.version_id=card_fees.version_id
        AND v.validation_status='pending' FOR SHARE OF v)
);
GRANT INSERT (fee_id,source_id,rule_type,minimum_amount,minimum_transactions,evaluation_period,
    currency,description,is_machine_evaluable) ON waiver_rules TO osakard_etl;
CREATE POLICY etl_insert ON waiver_rules FOR INSERT TO osakard_etl WITH CHECK (
    EXISTS (SELECT FROM card_fees f JOIN card_versions v USING(version_id)
        WHERE f.fee_id=waiver_rules.fee_id AND v.validation_status='pending' FOR SHARE OF v)
);
GRANT INSERT (pipeline_name,started_at,finished_at,status,records_processed,records_inserted,
    records_updated,records_rejected,execution_notes), UPDATE (pipeline_name,status,finished_at,
    records_processed,records_inserted,records_updated,records_rejected,execution_notes)
    ON etl_runs TO osakard_etl;
CREATE POLICY etl_insert ON etl_runs FOR INSERT TO osakard_etl WITH CHECK (status='running');
CREATE POLICY etl_update ON etl_runs FOR UPDATE TO osakard_etl USING (true) WITH CHECK (true);
GRANT INSERT (run_id,entity_name,record_reference,issue_type,severity,description,status,detected_at,resolved_at)
    ON data_quality_issues TO osakard_etl;
CREATE POLICY etl_insert ON data_quality_issues FOR INSERT TO osakard_etl
    WITH CHECK (status='open' AND resolved_at IS NULL);
-- IDENTITY allocates keys on INSERT without granting direct sequence access.
COMMIT;
