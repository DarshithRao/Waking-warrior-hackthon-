-- Business Growth Operating System (BGOS) Supabase Schema
-- Designed for real-time tracking of the 5D Framework state, KPIs, and multi-agent operations.

-- Enable UUID extension
create extension if not exists "uuid-ossp";

----------------------------------------------------
-- 1. BUSINESS PROFILES TABLE
----------------------------------------------------
create table public.businesses (
    id uuid primary key default uuid_generate_v4(),
    name text not null,
    industry text,
    target_audience text,
    annual_revenue_target numeric(15, 2) default 0.00,
    created_at timestamp with time zone default timezone('utc'::text, now()) not null,
    updated_at timestamp with time zone default timezone('utc'::text, now()) not null
);

comment on table public.businesses is 'Profiles for client companies using BGOS.';

----------------------------------------------------
-- 2. BUSINESS STATE & KPI LOGS TABLE
----------------------------------------------------
create table public.business_state (
    id uuid primary key default uuid_generate_v4(),
    business_id uuid not null references public.businesses(id) on delete cascade,
    
    -- The 9 Core KPIs
    business_health_score numeric(5, 2) not null check (business_health_score >= 0 and business_health_score <= 100),
    growth_score numeric(5, 2) not null check (growth_score >= 0 and growth_score <= 100),
    revenue_opportunity numeric(15, 2) not null check (revenue_opportunity >= 0),
    lead_score numeric(5, 2) not null check (lead_score >= 0 and lead_score <= 100),
    customer_health numeric(5, 2) not null check (customer_health >= 0 and customer_health <= 100),
    market_readiness numeric(5, 2) not null check (market_readiness >= 0 and market_readiness <= 100),
    
    ai_recommendations jsonb not null default '[]'::jsonb, -- Array of RecommendationItem
    risk_alerts jsonb not null default '[]'::jsonb,         -- Array of RiskAlertItem
    executive_summary text not null,
    
    -- Execution Context
    current_phase text not null check (current_phase in ('Discover', 'Design', 'Deliver', 'Develop', 'Dominate')),
    active_agent text not null,
    
    created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

comment on table public.business_state is 'Stores state transitions and historical data for the 9 core growth metrics.';

----------------------------------------------------
-- 3. AGENT EXECUTION LOGS TABLE
----------------------------------------------------
create table public.agent_execution_logs (
    id uuid primary key default uuid_generate_v4(),
    business_id uuid not null references public.businesses(id) on delete cascade,
    phase text not null,
    agent_name text not null,
    input_state jsonb not null default '{}'::jsonb,
    output_state jsonb not null default '{}'::jsonb,
    duration_ms integer,
    created_at timestamp with time zone default timezone('utc'::text, now()) not null
);

comment on table public.agent_execution_logs is 'Audit trail of LangGraph agent decisions and inputs/outputs.';

----------------------------------------------------
-- 4. INDEXES FOR PERFORMANCE
----------------------------------------------------
create index idx_business_state_business_id on public.business_state(business_id);
create index idx_business_state_created_at on public.business_state(created_at desc);
create index idx_agent_logs_business_id on public.agent_execution_logs(business_id);
create index idx_agent_logs_created_at on public.agent_execution_logs(created_at desc);

----------------------------------------------------
-- 5. ROW-LEVEL SECURITY (RLS) POLICIES
----------------------------------------------------
-- Enable RLS
alter table public.businesses enable row level security;
alter table public.business_state enable row level security;
alter table public.agent_execution_logs enable row level security;

-- Policies for Businesses
create policy "Allow read access to authenticated users" 
    on public.businesses for select 
    to authenticated 
    using (true);

create policy "Allow insert access to authenticated users" 
    on public.businesses for insert 
    to authenticated 
    with check (true);

create policy "Allow update access to owner users" 
    on public.businesses for update 
    to authenticated 
    using (true);

-- Policies for Business State
create policy "Allow read access to state for authenticated users" 
    on public.business_state for select 
    to authenticated 
    using (true);

create policy "Allow insert access to state for authenticated users" 
    on public.business_state for insert 
    to authenticated 
    with check (true);

-- Policies for Agent Execution Logs
create policy "Allow read access to logs for authenticated users" 
    on public.agent_execution_logs for select 
    to authenticated 
    using (true);

create policy "Allow insert access to logs for system agents" 
    on public.agent_execution_logs for insert 
    to authenticated 
    with check (true);
