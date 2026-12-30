-- PostgreSQL 17. Run after application migrations, inside the same release
-- transaction when possible. Only application-owned relations are in scope.
DO $restrict$
DECLARE
    relation regclass;
    sequence_oid regclass;
    targets regclass[] := ARRAY[
        'public.alembic_version','public.banks','public.credit_cards','public.data_sources',
        'public.etl_runs','public.card_versions','public.interest_rates','public.card_fees',
        'public.waiver_rules','public.card_rewards','public.spending_categories',
        'public.reward_categories','public.card_requirements','public.data_quality_issues'
    ]::regclass[];
BEGIN
    FOREACH relation IN ARRAY targets LOOP
        EXECUTE format('REVOKE ALL PRIVILEGES ON TABLE %s FROM service_role', relation);
        IF has_table_privilege('service_role',relation,'SELECT,INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER,MAINTAIN')
           OR has_any_column_privilege('service_role',relation,'SELECT,INSERT,UPDATE,REFERENCES') THEN
            RAISE EXCEPTION 'Unexpected remaining effective access on %', relation;
        END IF;
    END LOOP;
    FOR sequence_oid IN
        SELECT s.oid FROM pg_catalog.pg_depend d JOIN pg_catalog.pg_class s ON s.oid=d.objid
        WHERE d.classid='pg_class'::regclass AND d.refclassid='pg_class'::regclass
          AND d.refobjid=ANY(targets) AND d.deptype IN ('i','a') AND s.relkind='S'
    LOOP
        EXECUTE format('REVOKE ALL PRIVILEGES ON SEQUENCE %s FROM service_role', sequence_oid);
        IF has_sequence_privilege('service_role',sequence_oid,'SELECT,USAGE,UPDATE') THEN
            RAISE EXCEPTION 'Unexpected remaining effective access on %', sequence_oid;
        END IF;
    END LOOP;
END
$restrict$;
