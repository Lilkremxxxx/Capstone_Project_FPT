
create schema if not exists benchmark;
create table if not exists benchmark.sessions (session date primary key, sealed_at timestamptz, files jsonb);
create table if not exists benchmark.predictions (
  session date, ticker text, system text, label text, p_flat real, p_down real, p_up real, explanation text,
  started_at timestamptz, file_sha256 text, primary key (session, ticker, system));
create table if not exists benchmark.outcomes (
  session date, ticker text, end_date date, fwd_pct real, excess_pct real, sigma_pct real, label text,
  primary key (session, ticker));
create table if not exists benchmark.scores_session (
  session date, system text, n int, missing int, acc real, mcc real, f1_macro real, auc_updown real, logloss real,
  primary key (session, system));
create table if not exists benchmark.scores_cumulative (
  system text primary key, n_sessions int, n int, acc real, mcc real, mcc_lo real, mcc_hi real, f1_macro real,
  auc_updown real, logloss real, updated_at timestamptz default now());
create table if not exists benchmark.scores_paired (
  system text, baseline text, n_sessions int, d_acc real, d_acc_lo real, d_acc_hi real, d_logloss real,
  d_logloss_lo real, d_logloss_hi real, updated_at timestamptz default now(), primary key (system, baseline));
create table if not exists benchmark.gemini_backfill (
  session date, ticker text, label text, p_flat real, p_down real, p_up real, explanation text, cutoff timestamptz,
  run_at timestamptz, note text, primary key (session, ticker));
create or replace view benchmark.v_compare as
  select o.session, o.ticker, o.label as outcome, o.excess_pct,
         g.label as agent_label, g.p_up as agent_p_up, g.p_down as agent_p_down, g.p_flat as agent_p_flat,
         g.explanation as agent_explanation,
         t.label as team_label, t.p_up as team_p_up, t.p_down as team_p_down, t.p_flat as team_p_flat,
         t.explanation as team_explanation
  from (select distinct session, ticker from benchmark.predictions) k
  left join benchmark.outcomes o using (session, ticker)
  left join benchmark.predictions g on g.session = k.session and g.ticker = k.ticker and g.system = 'gemini'
  left join benchmark.predictions t on t.session = k.session and t.ticker = k.ticker and t.system = 'team';

begin;
create temp table s_sessions (like benchmark.sessions including defaults) on commit drop;
\copy s_sessions (session,sealed_at,files) from '/tmp/bench_load/sessions.csv' csv header
create temp table s_predictions (like benchmark.predictions including defaults) on commit drop;
\copy s_predictions (session,ticker,system,label,p_flat,p_down,p_up,explanation,started_at,file_sha256) from '/tmp/bench_load/predictions.csv' csv header
create temp table s_outcomes (like benchmark.outcomes including defaults) on commit drop;
\copy s_outcomes (session,ticker,end_date,fwd_pct,excess_pct,sigma_pct,label) from '/tmp/bench_load/outcomes.csv' csv header
create temp table s_scores_session (like benchmark.scores_session including defaults) on commit drop;
\copy s_scores_session (session,system,n,missing,acc,mcc,f1_macro,auc_updown,logloss) from '/tmp/bench_load/scores_session.csv' csv header
create temp table s_scores_cumulative (like benchmark.scores_cumulative including defaults) on commit drop;
\copy s_scores_cumulative (system,n_sessions,n,acc,mcc,mcc_lo,mcc_hi,f1_macro,auc_updown,logloss) from '/tmp/bench_load/scores_cumulative.csv' csv header
create temp table s_scores_paired (like benchmark.scores_paired including defaults) on commit drop;
\copy s_scores_paired (system,baseline,n_sessions,d_acc,d_acc_lo,d_acc_hi,d_logloss,d_logloss_lo,d_logloss_hi) from '/tmp/bench_load/scores_paired.csv' csv header
create temp table s_gemini_backfill (like benchmark.gemini_backfill including defaults) on commit drop;
\copy s_gemini_backfill (session,ticker,label,p_flat,p_down,p_up,explanation,cutoff,run_at,note) from '/tmp/bench_load/gemini_backfill.csv' csv header
insert into benchmark.sessions select * from s_sessions on conflict (session) do nothing;
insert into benchmark.predictions select * from s_predictions on conflict do nothing;
update benchmark.predictions p set explanation = s.explanation from s_predictions s where p.session = s.session and p.ticker = s.ticker and p.system = s.system and p.explanation is null and s.explanation is not null;
delete from benchmark.outcomes;
insert into benchmark.outcomes select * from s_outcomes;
delete from benchmark.scores_session;
insert into benchmark.scores_session select * from s_scores_session;
delete from benchmark.scores_cumulative;
insert into benchmark.scores_cumulative select * from s_scores_cumulative;
delete from benchmark.scores_paired;
insert into benchmark.scores_paired select * from s_scores_paired;
delete from benchmark.gemini_backfill;
insert into benchmark.gemini_backfill select * from s_gemini_backfill;
commit;
select 'predictions', count(*) from benchmark.predictions union all select 'sessions', count(*) from benchmark.sessions union all select 'outcomes', count(*) from benchmark.outcomes;
