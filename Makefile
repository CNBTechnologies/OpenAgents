PYTHON ?= python3

install:
	cd backend && $(PYTHON) -m pip install -e .[dev]

run:
	PYTHONPATH=backend MODE=$${MODE-local} uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload

test:
	cd backend && PYTHONPATH=. pytest

lint:
	cd backend && ruff check app

docker-build:
	docker build -t openclaw-control-panel:1.0 .

docker-up:
	docker compose up -d --build

frontend-install:
	cd frontend && npm install

frontend-dev:
	cd frontend && npm run dev

frontend-build:
	cd frontend && npm run build
