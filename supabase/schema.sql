-- Zolify remote config: every installed copy reads this table when it opens.
-- Anyone may READ (the app uses the public/publishable key); only the admin account may WRITE.

create table if not exists public.app_config (
  key        text primary key,
  value      text not null,
  updated_at timestamptz not null default now()
);

alter table public.app_config enable row level security;

drop policy if exists "public read" on public.app_config;
create policy "public read" on public.app_config for select to anon, authenticated using (true);

-- Admins are listed here by auth user id (add yours after creating the admin user in Supabase Auth).
create table if not exists public.app_admins (user_id uuid primary key references auth.users(id) on delete cascade);
alter table public.app_admins enable row level security;  -- no policies: not readable or writable from the app

create or replace function public.is_app_admin() returns boolean
language sql stable security definer set search_path = '' as $$
  select exists (select 1 from public.app_admins where user_id = (select auth.uid()));
$$;

drop policy if exists "admin write" on public.app_config;
create policy "admin write" on public.app_config for all to authenticated
  using ((select public.is_app_admin())) with check ((select public.is_app_admin()));

create or replace function public.touch_app_config() returns trigger
language plpgsql set search_path = '' as $$ begin new.updated_at = now(); return new; end $$;
drop trigger if exists app_config_touch on public.app_config;
create trigger app_config_touch before update on public.app_config for each row execute function public.touch_app_config();

insert into public.app_config (key, value) values
  ('name', 'Zolify'),
  ('tagline', 'RIDE THE WAVE'),
  ('developer', 'Nani'),
  ('quote', ''),
  ('accent', '#FF4D2E')
on conflict (key) do nothing;
