create table if not exists benchmark.team_shap (
  session date, ticker text, tilt real, drivers jsonb, model_manifest_sha256 text, computed_at timestamptz default now(),
  primary key (session, ticker));
begin;
create temp table s (like benchmark.team_shap including defaults) on commit drop;
\copy s (session,ticker,tilt,drivers,model_manifest_sha256) from '/tmp/shap_load/team_shap.csv' csv header
insert into benchmark.team_shap (session,ticker,tilt,drivers,model_manifest_sha256) select session,ticker,tilt,drivers,model_manifest_sha256 from s on conflict (session, ticker) do update set tilt = excluded.tilt, drivers = excluded.drivers, model_manifest_sha256 = excluded.model_manifest_sha256, computed_at = now();
commit;
select count(*) from benchmark.team_shap;
