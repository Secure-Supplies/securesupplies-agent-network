-- READ-ONLY affiliate attribution preflight for Creator Network.
-- Run with a read-only database role in staging or an approved read-only session.
-- This script does not create, update, delete, grant or revoke anything.

-- 1. Existing attribution table shape and constraints.
select table_name, column_name, data_type, is_nullable, column_default
from information_schema.columns
where table_schema='public'
  and table_name in (
    'profiles','affiliate_profiles','offers','referral_links',
    'click_events','conversions','commission_entries','webhook_events','audit_logs'
  )
order by table_name, ordinal_position;

-- 2. Current row counts. Counts are operational inventory, not proof of sales.
select 'profiles' as table_name, count(*)::bigint as row_count from public.profiles
union all select 'affiliate_profiles', count(*) from public.affiliate_profiles
union all select 'offers', count(*) from public.offers
union all select 'referral_links', count(*) from public.referral_links
union all select 'click_events', count(*) from public.click_events
union all select 'conversions', count(*) from public.conversions
union all select 'commission_entries', count(*) from public.commission_entries
union all select 'webhook_events', count(*) from public.webhook_events
union all select 'audit_logs', count(*) from public.audit_logs
order by table_name;

-- 3. Provider event processing and signature-verification summary.
-- Does not select raw_payload or customer data.
select source, event_type, signature_verified,
       (processed_at is not null) as processed,
       count(*)::bigint as event_count
from public.webhook_events
group by source, event_type, signature_verified, (processed_at is not null)
order by source, event_type, signature_verified, processed;

-- 4. Existing indexes and uniqueness controls.
select t.relname as table_name, i.relname as index_name,
       ix.indisunique as is_unique, pg_get_indexdef(i.oid) as index_definition
from pg_class t
join pg_index ix on t.oid=ix.indrelid
join pg_class i on i.oid=ix.indexrelid
join pg_namespace n on n.oid=t.relnamespace
where n.nspname='public'
  and t.relname in ('referral_links','click_events','conversions',
                    'commission_entries','webhook_events')
order by t.relname, i.relname;

-- 5. Existing RLS policies. Review role expansion and SECURITY DEFINER helper functions.
select schemaname, tablename, policyname, roles, cmd, qual, with_check
from pg_policies
where schemaname='public'
  and tablename in ('affiliate_profiles','referral_links','click_events',
                    'conversions','commission_entries','webhook_events')
order by tablename, policyname;

-- 6. Existing offers. Verify merchant/product page and tracking terms separately;
-- an active database offer flag does not prove checkout or affiliate terms are live.
select slug, name, kind, is_active, currency, list_price_minor
from public.offers
order by slug;
