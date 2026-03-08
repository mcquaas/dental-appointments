#!/usr/bin/env bash
# Run this script ON THE EC2 SERVER (dental.proxant.ai) as root or with sudo.
# It installs nginx, certbot, obtains a Let's Encrypt cert, and configures nginx to proxy to the app.
#
# Prereqs: DNS for dental.proxant.ai must point to this server (port 80 and 443 open).
# Optional: CERTBOT_EMAIL=your@email.com (for Let's Encrypt expiry notices).

set -e
DOMAIN="dental.proxant.ai"
EMAIL="${CERTBOT_EMAIL:-admin@proxant.ai}"

echo "=== Installing nginx and certbot (pip) on Amazon Linux 2023 ==="
dnf install -y nginx

python3 -m venv /opt/certbot
/opt/certbot/bin/pip install --upgrade pip
/opt/certbot/bin/pip install certbot certbot-nginx
ln -sf /opt/certbot/bin/certbot /usr/bin/certbot

echo "=== Initial nginx config for $DOMAIN (port 80) ==="
cat > /etc/nginx/conf.d/dental.conf << 'NGINX80'
server {
    listen 80;
    server_name dental.proxant.ai;
    root /var/www/html;
    location / {
        try_files $uri $uri/ =404;
    }
    location /.well-known/acme-challenge/ {
        root /var/www/html;
    }
}
NGINX80

mkdir -p /var/www/html
systemctl enable nginx
systemctl start nginx || true
nginx -t && systemctl reload nginx

echo "=== Requesting Let's Encrypt certificate for $DOMAIN ==="
certbot --nginx -d "$DOMAIN" --non-interactive --agree-tos --email "$EMAIL"

echo "=== Configuring nginx to proxy app (frontend :3000, backend :8000) with SSL ==="
cat > /etc/nginx/conf.d/dental.conf << 'NGINXSSL'
server {
    listen 80;
    server_name dental.proxant.ai;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name dental.proxant.ai;

    ssl_certificate /etc/letsencrypt/live/dental.proxant.ai/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/dental.proxant.ai/privkey.pem;
    include /etc/letsencrypt/options-ssl-nginx.conf;
    ssl_dhparam /etc/letsencrypt/ssl-dhparams.pem;

    location /api/ {
        proxy_pass http://127.0.0.1:8000/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /webhooks/ {
        proxy_pass http://127.0.0.1:8000/webhooks/;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
    }
}
NGINXSSL

nginx -t && systemctl reload nginx

echo "=== Setting up cert renewal (cron) ==="
command -v crontab &>/dev/null || dnf install -y cronie
(crontab -l 2>/dev/null | grep -v certbot; echo "0 3 * * * /usr/bin/certbot renew --quiet --post-hook 'systemctl reload nginx'") | crontab -

echo "=== Done. HTTPS: https://$DOMAIN ==="
echo "Ensure backend runs on 127.0.0.1:8000 and frontend on 127.0.0.1:3000."
