#!/bin/sh
# Installs the production units for the current user and writes BE/.env.production once. Starts nothing.
#   sh deploy/install.sh finstar.example.com
set -eu
domain="${1:?usage: install.sh <public domain>}"
root=$(cd "$(dirname "$0")/.." && pwd)
envfile="$root/BE/.env.production"
if [ ! -e "$envfile" ]; then
  sed -e "s|finstar.example.com|$domain|g" "$root/deploy/production.env.example" > "$envfile"
  chmod 600 "$envfile"
  echo "wrote $envfile"
fi
if [ -e "$root/BE/.env" ]; then chmod 600 "$root/BE/.env"; fi
mkdir -p "$HOME/.config/systemd/user"
for u in finstar-console finstar-console-worker finstar-console-mlops finstar-console-backup finstar-console-cloudflared finstar-console-tailscale; do
  cp "$root/deploy/$u.service" "$HOME/.config/systemd/user/"
done
cp "$root/deploy/finstar-console-backup.timer" "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
echo "Installed. Build + start: sh deploy/update.sh; then systemctl --user enable --now finstar-console finstar-console-worker finstar-console-mlops finstar-console-backup.timer"
