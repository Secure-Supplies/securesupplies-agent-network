-- 002_affiliate_and_lead_attribution.sql
-- REVIEW-ONLY DRAFT — NOT APPLIED.
-- Target: existing secure-supplies-creator-network project.
-- This project already has public.profiles, public.affiliate_profiles,
-- public.commission_entries, public.offers and public.webhook_events.
-- It does NOT currently expose member_profiles or jarvis_agents.
--
-- IMPORTANT: reconcile migration history/schema drift, inspect existing
-- conversions, provider webhook semantics, grants and RLS policies, then
-- apply only in a disposable/staging branch after review and tests.
--
-- No commission balances, coin/token balances, giveaway entries or payout
-- entitlements are created by this migration. No client write policies are
-- granted. Webhook writes must come from a trusted server-side service role
-- after signature verification and idempotency checks.

begin;

create table if not exists public.affiliate_tracking_links (
  id uuid primary key default gen_random_uuid(),
  owner_profile_id uuid not null
    references public.profiles(id) on delete restrict,
  affiliate_profile_id uuid
    references public.affiliate_profiles(id) on delete restrict,
  platform text not null
    check (platform in ('gumroad','payhip','whop','patreon','pcbway','b2b_quote')),
  offer_slug text not null,
  tracking_code text not null unique,
  destination_url text not null,
  status text not null default 'pending_verification'
    check (status in ('pending_verification','active','paused','revoked')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  constraint affiliate_tracking_links_destination_https
    check (destination_url ~ '^https://')
);

create index if not exists ix_affiliate_tracking_links_owner
  on public.affiliate_tracking_links(owner_profile_id);
create index if not exists ix_affiliate_tracking_links_affiliate
  on public.affiliate_tracking_links(affiliate_profile_id);
create index if not exists ix_affiliate_tracking_links_status
  on public.affiliate_tracking_links(status);

-- Clicks are analytics events only. A click never creates a conversion,
-- commission, subscription, points balance or giveaway entry.
create table if not exists public.affiliate_link_events (
  id uuid primary key default gen_random_uuid(),
  tracking_link_id uuid not null
    references public.affiliate_tracking_links(id) on delete restrict,
  event_type text not null
    check (event_type in ('click','redirect','conversion_notice','refund_notice')),
  provider_event_id text,
  occurred_at timestamptz not null default now(),
  received_at timestamptz not null default now(),
  metadata jsonb not null default '{}'::jsonb,
  constraint affiliate_link_events_provider_event_unique
    unique (provider_event_id)
);

create index if not exists ix_affiliate_link_events_link_time
  on public.affiliate_link_events(tracking_link_id, occurred_at desc);

-- Conversion evidence only. This table does not assert that the platform
-- pays SSG or the affiliate. provider_event_id is the idempotency key.
create table if not exists public.affiliate_conversion_evidence (
  id uuid primary key default gen_random_uuid(),
  tracking_link_id uuid not null
    references public.affiliate_tracking_links(id) on delete restrict,
  owner_profile_id uuid not null
    references public.profiles(id) on delete restrict,
  provider text not null
    check (provider in ('gumroad','payhip','whop','patreon','pcbway','manual')),
  provider_event_id text not null,
  external_order_ref text,
  currency char(3),
  gross_amount_minor bigint
    check (gross_amount_minor is null or gross_amount_minor >= 0),
  evidence_status text not null default 'received_unverified'
    check (evidence_status in ('received_unverified','signature_verified','human_verified','refunded','rejected')),
  signature_verified_at timestamptz,
  verified_by uuid references public.profiles(id) on delete restrict,
  verified_at timestamptz,
  occurred_at timestamptz,
  received_at timestamptz not null default now(),
  payload_sha256 text,
  notes text,
  constraint affiliate_conversion_provider_event_unique
    unique (provider, provider_event_id),
  constraint affiliate_conversion_verification_consistency
    check (
      (evidence_status <> 'human_verified')
      or (verified_by is not null and verified_at is not null)
    )
);

create index if not exists ix_affiliate_conversion_evidence_owner
  on public.affiliate_conversion_evidence(owner_profile_id, received_at desc);
create index if not exists ix_affiliate_conversion_evidence_link
  on public.affiliate_conversion_evidence(tracking_link_id, received_at desc);

-- B2B lead records contain business contact data and must never be exposed
-- to anonymous users or public MCP/agent endpoints.
create table if not exists public.commercial_lead_intake (
  id uuid primary key default gen_random_uuid(),
  sourced_by_agent_ref text,
  owner_profile_id uuid references public.profiles(id) on delete restrict,
  vertical text not null
    check (vertical in ('bulk_fuel_def','maritime_marine','hydrogen_clean_energy','pcb_hardware','food_industrial')),
  company_name text not null,
  contact_name text,
  contact_email text,
  contact_phone text,
  contact_channel text,
  region text not null,
  requirement_summary text not null,
  estimated_volume_or_scope text,
  qualification_score smallint not null
    check (qualification_score between 1 and 10),
  qualification_evidence jsonb not null default '{}'::jsonb,
  status text not null default 'new_unverified'
    check (status in ('new_unverified','needs_review','qualified','quoted','closed_won','rejected','archived')),
  consent_or_lawful_basis text,
  assigned_to uuid references public.profiles(id) on delete restrict,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists ix_commercial_lead_intake_owner
  on public.commercial_lead_intake(owner_profile_id, created_at desc);
create index if not exists ix_commercial_lead_intake_status_score
  on public.commercial_lead_intake(status, qualification_score desc, created_at desc);
create index if not exists ix_commercial_lead_intake_vertical_region
  on public.commercial_lead_intake(vertical, region);

alter table public.affiliate_tracking_links enable row level security;
alter table public.affiliate_link_events enable row level security;
alter table public.affiliate_conversion_evidence enable row level security;
alter table public.commercial_lead_intake enable row level security;

-- Users can inspect only their own link metadata. No client INSERT/UPDATE/DELETE.
drop policy if exists affiliate_tracking_links_owner_select on public.affiliate_tracking_links;
create policy affiliate_tracking_links_owner_select
  on public.affiliate_tracking_links
  for select to authenticated
  using (owner_profile_id = (select auth.uid()));

-- Affiliate event and conversion evidence are read-only to the owner.
drop policy if exists affiliate_link_events_owner_select on public.affiliate_link_events;
create policy affiliate_link_events_owner_select
  on public.affiliate_link_events
  for select to authenticated
  using (
    exists (
      select 1
      from public.affiliate_tracking_links l
      where l.id = tracking_link_id
        and l.owner_profile_id = (select auth.uid())
    )
  );

drop policy if exists affiliate_conversion_evidence_owner_select on public.affiliate_conversion_evidence;
create policy affiliate_conversion_evidence_owner_select
  on public.affiliate_conversion_evidence
  for select to authenticated
  using (owner_profile_id = (select auth.uid()));

-- Lead owner can see their own records. Staff visibility must be granted
-- only after verifying the existing is_staff() helper's security and grants.
drop policy if exists commercial_lead_intake_owner_select on public.commercial_lead_intake;
create policy commercial_lead_intake_owner_select
  on public.commercial_lead_intake
  for select to authenticated
  using (owner_profile_id = (select auth.uid()));

-- No INSERT/UPDATE/DELETE policy is created for authenticated or anon.
-- Trusted webhook/lead-ingestion services must use a server-side role,
-- validate signatures, enforce provider/event idempotency and write audit logs.
-- Do not expose service-role credentials to agents, browsers or Mac clients.

commit;

-- Post-deploy verification queries (run only after approved staging deployment):
-- select tablename, rowsecurity from pg_tables
-- where schemaname='public' and tablename in
-- ('affiliate_tracking_links','affiliate_link_events',
--  'affiliate_conversion_evidence','commercial_lead_intake');
-- select policyname, tablename, roles, cmd, qual, with_check
-- from pg_policies where schemaname='public'
-- and tablename in ('affiliate_tracking_links','affiliate_link_events',
--  'affiliate_conversion_evidence','commercial_lead_intake');
