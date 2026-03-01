# Deployment Guide

## Mac Mini (Apple Silicon, Local Mode)

1. Install Python 3.11+ and Homebrew.
2. Clone repo to `/opt/openclaw-control-panel`.
3. Configure `.env`:
   - `MODE=local`
   - `HOST=127.0.0.1`
   - `SQLITE_PATH=./data/openclaw.db`
4. Run:
   ```bash
   make install
   make run
   ```
5. Optional persistent service:
   ```bash
   cp deploy/launchd/com.openclaw.control-panel.plist ~/Library/LaunchAgents/
   launchctl load ~/Library/LaunchAgents/com.openclaw.control-panel.plist
   ```

## VPS (1-2GB RAM, Single Node)

1. Provision Ubuntu 22.04+ VM.
2. Install Python, Nginx, and system dependencies.
3. Configure `.env`:
   - `MODE=vps`
   - `SQLITE_PATH=/var/lib/openclaw/openclaw.db`
   - Optional `REDIS_URL` if enabling redis sidecar.
4. Start service:
   ```bash
   make install
   sudo cp deploy/systemd/openclaw-control-panel.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now openclaw-control-panel
   ```
5. Place Nginx reverse proxy:
   ```nginx
   server {
     listen 80;
     server_name _;
     location / {
       proxy_pass http://127.0.0.1:8080;
       proxy_set_header Host $host;
       proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       proxy_http_version 1.1;
       proxy_set_header Upgrade $http_upgrade;
       proxy_set_header Connection "upgrade";
     }
   }
   ```

## Enterprise Kubernetes Cluster

1. Build and publish image:
   ```bash
   docker build -t registry.example.com/openclaw-control-panel:1.0 .
   docker push registry.example.com/openclaw-control-panel:1.0
   ```
2. Edit `deploy/k8s/deployment.yaml` image value.
3. Provision managed PostgreSQL and Redis.
4. Apply manifests:
   ```bash
   kubectl apply -f deploy/k8s/namespace.yaml
   kubectl apply -f deploy/k8s/configmap.yaml
   kubectl apply -f deploy/k8s/secrets.example.yaml
   kubectl apply -f deploy/k8s/deployment.yaml
   kubectl apply -f deploy/k8s/service.yaml
   kubectl apply -f deploy/k8s/hpa.yaml
   ```
5. Integrate ingress, cert-manager, and external auth upstream.
6. Enable enterprise mode with RBAC/JWT settings in secret values.
