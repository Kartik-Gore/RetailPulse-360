-- Schema reference for an empty Supabase project. The hosted database already has these objects.
create table public.retailpulse_metrics (
  month text not null check (month ~ '^[0-9]{4}-[0-9]{2}$'),
  state text not null check (state ~ '^[A-Z]{2}$'),
  segment text not null check (segment ~ '^([A-Z]{2} to [A-Z]{2})?[|][0-3]$'),
  orders integer not null, goods_cents bigint not null, dated integer not null,
  late integer not null, severe integer not null, delivery_days integer not null,
  reviews integer not null, stars integer not null, low_scores integer not null,
  after_receipt integer not null, low_after_receipt integer not null,
  primary key (month,state,segment)
);
alter table public.retailpulse_metrics enable row level security;
revoke all on public.retailpulse_metrics from public, anon, authenticated;
grant select on public.retailpulse_metrics to anon;
create policy read_public_metrics on public.retailpulse_metrics for select to anon using (true);

create view public.retailpulse_months with (security_invoker=true) as
select month, jsonb_agg(jsonb_build_array(month,state,segment,orders,goods_cents,dated,late,severe,delivery_days,reviews,stars,low_scores,after_receipt,low_after_receipt) order by state collate "C",segment collate "C") as metrics
from public.retailpulse_metrics group by month;
revoke all on public.retailpulse_months from public, anon, authenticated;
grant select on public.retailpulse_months to anon;
