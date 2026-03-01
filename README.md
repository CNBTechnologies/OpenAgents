# OpenClaw Control Panel v1.0

## Directory Structure

```text
.
├── backend
│   ├── app
│   │   ├── api
│   │   ├── core
│   │   ├── domain
│   │   ├── infrastructure
│   │   │   ├── cache
│   │   │   ├── db
│   │   │   ├── filesystem
│   │   │   └── jobs
│   │   ├── schemas
│   │   ├── security
│   │   └── services
│   ├── pyproject.toml
│   └── tests
├── frontend
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src
├── deploy
│   ├── k8s
│   ├── launchd
│   └── systemd
├── docs
│   └── deployment-guide.md
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── Makefile
```

## Quick Start

```bash
cp .env.example .env
make install
make run
```

Open `http://localhost:8080`.

## Frontend (React)

```bash
cd frontend
npm install
npm run dev
```

For production static assets:

```bash
cd frontend
npm run build
```

## Mode Switching

Set `MODE` in `.env`:
- `MODE=local`
- `MODE=vps`
- `MODE=enterprise`

Behavior is controlled by `backend/app/core/config.py` with automatic adapter switching.

## API Surface

- `GET /api/health`
- `GET /api/diagnostics`
- `GET /api/agents`
- `POST /api/agents`
- `POST /api/agents/{id}/start`
- `POST /api/agents/{id}/stop`
- `POST /api/install`
- `POST /api/repair`
- `DELETE /api/uninstall`
- `POST /api/execute`
- `POST /api/backup`
- `WS /api/ws/logs`

## Security Controls

- command allow-list and token sanitization
- YAML strict validation
- filesystem scope guard
- mode-aware rate limiting in enterprise mode
- role hierarchy enforcement via request headers
- optional tenant scoping via `X-Tenant-Id`

## DevOps Assets

- Multi-stage Dockerfile
- Compose stack for VPS and integration testing
- Kubernetes enterprise manifests
- GitHub Actions CI
- Systemd unit (VPS)
- macOS launchd plist (local mode)

See `docs/deployment-guide.md` for deployment playbooks.
