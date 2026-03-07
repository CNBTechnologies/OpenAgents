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
make frontend-install
make frontend-dev
```

For production assets:

```bash
make frontend-build
```

## Mode Switching

Set `MODE` in `.env`:
- `MODE=local`
- `MODE=vps`
- `MODE=enterprise`

Behavior is controlled by `backend/app/core/config.py` with automatic adapter switching.

## Auth Bootstrap

Use bootstrap endpoint once:

```bash
curl -X POST http://localhost:8080/api/auth/bootstrap
```

Default bootstrap credentials are configured by:
- `BOOTSTRAP_ADMIN_USERNAME`
- `BOOTSTRAP_ADMIN_PASSWORD`

Then login:

```bash
curl -X POST http://localhost:8080/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"admin12345"}'
```

## API Surface

- `GET /api/health`
- `POST /api/auth/bootstrap`
- `POST /api/auth/login`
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
- role hierarchy enforcement via token principal
- optional tenant scoping via principal tenant id

## DevOps Assets

- Multi-stage Dockerfile (Node build + Python runtime)
- Compose stack for VPS and integration testing
- Kubernetes enterprise manifests
- GitHub Actions CI
- Systemd unit (VPS)
- macOS launchd plist (local mode)

See `docs/deployment-guide.md` for deployment playbooks.
