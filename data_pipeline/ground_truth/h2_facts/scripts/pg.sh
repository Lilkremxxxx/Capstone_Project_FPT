#!/bin/bash
# Run SQL from stdin against fin_cap on the minipc (creds stay in ~/FPT_Capstone/.env there).
# usage: scripts/pg.sh [psql flags] < query.sql      e.g. scripts/pg.sh -At <<< "select 1"
exec timeout ${PGT:-120} ssh -o BatchMode=yes minipc 'set -a; . ~/FPT_Capstone/.env; set +a; PGPASSWORD="$PG_PASSWORD" psql -h "$PG_HOST" -p "$PG_PORT" -U "$PG_USER" -d "$PG_DATABASE" -X -P pager=off -v ON_ERROR_STOP=1 '"$*"' -f -'
