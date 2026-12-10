-- FridgeChef persistent user data
-- Run this entire script in Supabase Dashboard > SQL Editor.
-- Every row belongs to one authenticated Supabase user.
create table if not exists public.fridgechef_user_data (
    user_id uuid primary key references auth.users(id) on delete cascade,
    inventory jsonb not null default '[]'::jsonb,
    ingredient_meta jsonb not null default '{}'::jsonb,
    expiry_dates jsonb not null default '{}'::jsonb,
    recipes jsonb not null default '[]'::jsonb,
    recipe_history jsonb not null default '[]'::jsonb,
    shopping_list jsonb not null default '[]'::jsonb,
    updated_at timestamptz not null default now()
);

alter table public.fridgechef_user_data enable row level security;

-- Remove old policy names if this script is re-run.
drop policy if exists "Users can access their own FridgeChef data" on public.fridgechef_user_data;

create policy "Users can access their own FridgeChef data"
on public.fridgechef_user_data
for all
to authenticated
using (auth.uid() = user_id)
with check (auth.uid() = user_id);

-- Signed-in users can access the table only through the policy above.
revoke all on table public.fridgechef_user_data from anon;
grant select, insert, update, delete on table public.fridgechef_user_data to authenticated;

