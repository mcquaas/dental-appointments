#!/bin/bash
set -e
# Dental app server - Docker + Docker Compose
dnf update -y
dnf install -y docker git
systemctl enable docker
systemctl start docker
usermod -aG docker ec2-user
# Docker Compose v2 (plugin)
mkdir -p /usr/local/lib/docker/cli-plugins
curl -sSL "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/lib/docker/cli-plugins/docker-compose
chmod +x /usr/local/lib/docker/cli-plugins/docker-compose
# App directory
mkdir -p /opt/dental-app
chown ec2-user:ec2-user /opt/dental-app
echo "Dental app server ready. Deploy to /opt/dental-app" > /var/log/dental-userdata.log
