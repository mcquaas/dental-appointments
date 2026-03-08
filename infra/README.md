# Dental app – AWS EC2 (dental.proxant.ai)

**Account:** 192145725135  
**Profile:** `activamente`  
**Region:** us-east-2

## Resources

| Resource    | Value |
|------------|--------|
| Instance   | `i-0f92abe1079ddaf98` (Name: dental.proxant.ai) |
| Elastic IP | **3.135.69.71** |
| Security group | `sg-066cbcc225392805c` (dental-proxant-sg) |
| Key pair   | `dental-proxant-key` |
| SSH key file | `infra/dental-proxant-key.pem` (do not commit) |

## SSL (Let's Encrypt)

Certificado HTTPS con Let's Encrypt en el servidor:

**Desde tu máquina** (recomendado):

```bash
# Opcional: email para avisos de renovación
export CERTBOT_EMAIL=tu@email.com
./infra/run-letsencrypt-remote.sh
```

**O manual en el servidor:** copia `infra/letsencrypt-setup.sh` al servidor y ejecútalo con sudo:

```bash
scp -i infra/dental-proxant-key.pem infra/letsencrypt-setup.sh ec2-user@dental.proxant.ai:/tmp/
ssh -i infra/dental-proxant-key.pem ec2-user@dental.proxant.ai "sudo bash /tmp/letsencrypt-setup.sh"
```

El script instala nginx, certbot, pide el certificado para `dental.proxant.ai` y configura nginx para:

- **HTTPS** (443) → proxy a frontend (3000) y `/api/` a backend (8000)
- **HTTP** (80) → redirige a HTTPS

Renovación automática vía cron (diaria). Tras ejecutarlo, usa **https://dental.proxant.ai**.

## DNS (dental.proxant.ai)

**Configured in Route 53** (hosted zone `proxant.ai`):

- **dental.proxant.ai** → A → **3.135.69.71** (TTL 300)

Propagation may take a few minutes. Check with: `dig dental.proxant.ai` or `nslookup dental.proxant.ai`.

## SSH

```bash
ssh -i infra/dental-proxant-key.pem ec2-user@3.135.69.71
# or after DNS:
ssh -i infra/dental-proxant-key.pem ec2-user@dental.proxant.ai
```

## Ports

- **22** – SSH  
- **80** – HTTP (for reverse proxy)  
- **443** – HTTPS  
- **3000** – Next.js (if run directly)  
- **8000** – FastAPI (if run directly)

## Server setup (user data already ran)

- Docker + Docker Compose installed  
- App directory: `/opt/dental-app` (owned by `ec2-user`)

To deploy: copy the repo (or use git clone) to `/opt/dental-app`, then run `docker compose up -d` (after adding a production docker-compose or run backend/frontend manually).

---

## Cómo probar

### 1. Probar que el servidor responde

```bash
# SSH (desde la raíz del proyecto)
ssh -i infra/dental-proxant-key.pem ec2-user@dental.proxant.ai

# Dentro del servidor: comprobar Docker
docker --version
docker compose version
exit
```

Desde tu máquina, comprobar que el puerto 22 está abierto:

```bash
nc -zv dental.proxant.ai 22
# o: ssh -i infra/dental-proxant-key.pem -o ConnectTimeout=5 ec2-user@dental.proxant.ai "echo OK"
```

### 2. Desplegar la app y probar en el navegador

**Opción A – Desplegar con el script (recomendado)**

Desde la raíz del proyecto:

```bash
./infra/deploy.sh
```

Luego en el servidor se levantan backend y frontend (el script indica los comandos). Cuando estén corriendo:

- **App:** http://dental.proxant.ai:3000  
- **API docs:** http://dental.proxant.ai:8000/docs  

**Opción B – Desplegar a mano**

1. Subir código al servidor (ej. desde la raíz del repo):

   ```bash
   rsync -avz --exclude node_modules --exclude .venv --exclude .next -e "ssh -i infra/dental-proxant-key.pem" \
     ./ ec2-user@dental.proxant.ai:/opt/dental-app/
   ```

2. Conectar por SSH y en el servidor:

   ```bash
   # Backend (SQLite para no depender de Postgres)
   cd /opt/dental-app/backend
   echo 'USE_SQLITE=true
   CORS_ORIGINS=*
   APP_BASE_URL=https://dental.proxant.ai
   OPENAI_API_KEY=tu-key
   TWILIO_ACCOUNT_SID=...' > .env
   # Instalar y ejecutar (Python 3.11+)
   python3 -m venv .venv && source .venv/bin/activate
   pip install -e .
   uvicorn app.main:app --host 0.0.0.0 --port 8000 &

   # Frontend (apuntando al backend en el mismo host)
   cd /opt/dental-app/frontend
   echo 'NEXT_PUBLIC_API_URL=http://dental.proxant.ai:8000' > .env.local
   npm ci && npm run build && npm start &
   ```

3. Abrir en el navegador: **http://dental.proxant.ai:3000** y probar triage, reserva y (si está configurado) WhatsApp.

### 3. Probar WhatsApp en producción

- En Twilio, pon como webhook: `https://dental.proxant.ai/webhooks/whatsapp` (necesitas HTTPS o un túnel; con solo HTTP en 8000 la URL sería `http://dental.proxant.ai:8000/webhooks/whatsapp` si Twilio lo acepta).
- En `backend/.env` del servidor: `APP_BASE_URL=https://dental.proxant.ai` (o la URL por la que entras al frontend).
- Envía un mensaje al número de WhatsApp del consultorio y comprueba que el bot responde.

---

## AWS CLI commands (profile activamente)

```bash
# Instance status
aws ec2 describe-instances --profile activamente --region us-east-2 \
  --instance-ids i-0f92abe1079ddaf98 --query 'Reservations[0].Instances[0].[State.Name,PublicIpAddress]' --output table

# Stop instance
aws ec2 stop-instances --profile activamente --region us-east-2 --instance-ids i-0f92abe1079ddaf98

# Start instance (Elastic IP is retained)
aws ec2 start-instances --profile activamente --region us-east-2 --instance-ids i-0f92abe1079ddaf98
```
