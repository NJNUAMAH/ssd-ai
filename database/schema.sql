-- SSD AI Knowledge Base Schema for Supabase (PostgreSQL)

create table if not exists public.opportunities (
    id uuid primary key default gen_random_uuid(),
    title text not null,
    organization text,
    category text not null check (
        category in ('scholarship', 'fellowship', 'internship', 'graduate_programme', 'grant', 'competition', 'event')
    ),
    target_programmes text[] not null default '{}',
    study_level text,
    destination text,
    funding_type text,
    deadline_note text,
    apply_url text,
    summary text not null,
    is_active boolean not null default true,
    created_at timestamptz not null default now(),
    updated_at timestamptz not null default now()
);

create index if not exists idx_opportunities_active
    on public.opportunities (is_active);

create index if not exists idx_opportunities_category
    on public.opportunities (category);

create index if not exists idx_opportunities_programmes
    on public.opportunities using gin (target_programmes);

-- Enable Row Level Security and allow public read access for active opportunities
alter table public.opportunities enable row level security;

drop policy if exists "Allow public read access to active opportunities" on public.opportunities;
create policy "Allow public read access to active opportunities"
    on public.opportunities
    for select
    using (is_active = true);
