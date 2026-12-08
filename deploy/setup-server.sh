#!/usr/bin/env bash
# One-time server provisioning for FinanceFlow (Ubuntu 24.04). Idempotent:
# safe to re-run. Run as root ON THE SERVER, from the directory holding the
# deploy/ files:   sudo bash setup-server.sh
set -euo pipefail

APP_USER=financeflow
APP_DIR=/opt/financeflow
WEB_DIR=/var/www/financeflow
DOMAIN=financeflow.wadson.studio
HERE="$(cd "$(dirname "$0")" && pwd)"

echo "==> Packages"
apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq postgresql curl >/dev/null

echo "==> Postgres tuning"
PG_VERSION=$(ls /etc/postgresql | sort -V | tail -1)
install -m 644 "$HERE/postgresql-small.conf" "/etc/postgresql/$PG_VERSION/main/conf.d/financeflow.conf"
systemctl restart postgresql

echo "==> System user and directories"
id "$APP_USER" >/dev/null 2>&1 || useradd --system --home "$APP_DIR" --shell /usr/sbin/nologin "$APP_USER"
install -d -o "$APP_USER" -g "$APP_USER" "$APP_DIR" "$APP_DIR/releases" "$APP_DIR/shared" "$APP_DIR/backups"
install -d -o root -g root "$WEB_DIR" "$WEB_DIR/releases"

echo "==> uv"
if ! command -v uv >/dev/null; then
  curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR=/usr/local/bin UV_NO_MODIFY_PATH=1 sh
fi

echo "==> Database and backend.env"
ENV_FILE="$APP_DIR/shared/backend.env"
if [ ! -f "$ENV_FILE" ]; then
  DB_PASSWORD=$(openssl rand -hex 24)
  SECRET_KEY=$(openssl rand -hex 32)
  sudo -u postgres psql -v ON_ERROR_STOP=1 -q <<SQL
DO \$\$ BEGIN
  IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'financeflow') THEN
    CREATE ROLE financeflow LOGIN PASSWORD '$DB_PASSWORD';
  ELSE
    ALTER ROLE financeflow PASSWORD '$DB_PASSWORD';
  END IF;
END \$\$;
SQL
  sudo -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname='financeflow'" | grep -q 1 \
    || sudo -u postgres createdb -O financeflow financeflow
  umask 077
  cat > "$ENV_FILE" <<ENV
ENVIRONMENT=production
DATABASE_URL=postgresql+psycopg://financeflow:$DB_PASSWORD@localhost:5432/financeflow
SECRET_KEY=$SECRET_KEY
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7
CORS_ORIGINS=https://$DOMAIN
LOG_LEVEL=INFO
# Alert e-mails disabled until SMTP is configured (alerts still show in the app).
SMTP_HOST=
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
EMAIL_FROM=no-reply@$DOMAIN
ENV
  chown "$APP_USER:$APP_USER" "$ENV_FILE"
  chmod 600 "$ENV_FILE"
  echo "    created $ENV_FILE (secrets generated on the server)"
else
  echo "    $ENV_FILE already exists, kept as is"
fi

echo "==> systemd unit"
install -m 644 "$HERE/financeflow-api.service" /etc/systemd/system/financeflow-api.service
systemctl daemon-reload
systemctl enable financeflow-api.service >/dev/null

echo "==> nginx site"
install -m 644 "$HERE/nginx-security-headers.conf" /etc/nginx/snippets/financeflow-security-headers.conf
# Only on first install: certbot edits this file in place to add HTTPS, and
# overwriting it on a re-run would silently drop the TLS config.
if [ ! -e /etc/nginx/sites-available/financeflow ]; then
  install -m 644 "$HERE/nginx-financeflow.conf" /etc/nginx/sites-available/financeflow
else
  echo "    site config exists (possibly certbot-managed), kept as is"
fi
[ -e /etc/nginx/sites-enabled/financeflow ] || ln -s /etc/nginx/sites-available/financeflow /etc/nginx/sites-enabled/financeflow
nginx -t && systemctl reload nginx

echo "==> Daily database backup (03:15, keeps 14 days)"
cat > /etc/cron.d/financeflow-backup <<CRON
15 3 * * * postgres pg_dump -Fc financeflow > $APP_DIR/backups/financeflow-\$(date +\%F).dump && find $APP_DIR/backups -name '*.dump' -mtime +14 -delete
CRON
chown postgres:postgres "$APP_DIR/backups"

echo "==> Done. Next: run deploy/deploy.sh from your machine, then enable HTTPS:"
echo "    certbot --nginx -d $DOMAIN"
