#!/bin/sh
# Daily dump of finstar_app (+ BE/.env, which holds SECRET_KEY: without it every TOTP/passkey secret is lost). Keeps 14 days.
set -eu
DEST="${FC_BACKUP_DIR:-$HOME/backups/finstar-console}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STAMP="$(date +%Y%m%d-%H%M%S)"
umask 077
mkdir -p "$DEST"
chmod 700 "$DEST"
OUT="$DEST/finstar_app-$STAMP.dump"
docker exec postgres pg_dump -U cloud -Fc finstar_app > "$OUT.part"
docker exec -i postgres pg_restore --list < "$OUT.part" > /dev/null
mv "$OUT.part" "$OUT"
cp "$ROOT/BE/.env" "$DEST/env-current"  # one copy, overwritten: old secrets do not pile up
cp "$ROOT/BE/.env.production" "$DEST/env-production-current"
find "$DEST" -type f \( -name 'finstar_app-*.dump' -o -name '*.part' -o -name 'env-*' \) -mtime +14 -delete
echo "backup ok: $OUT ($(du -h "$OUT" | cut -f1))"
