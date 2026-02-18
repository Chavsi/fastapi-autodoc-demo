.PHONY: help install run dev test migrate docker-up docker-down clean

help:
	@echo "Comandos disponibles:"
	@echo "  make install    - Instalar dependencias"
	@echo "  make run        - Correr servidor (prod)"
	@echo "  make dev        - Correr servidor (dev con reload)"
	@echo "  make test       - Correr tests"
	@echo "  make migrate    - Crear nueva migracion"
	@echo "  make upgrade    - Aplicar migraciones"
	@echo "  make docker-up  - Levantar con Docker"
	@echo "  make docker-down- Bajar Docker"
	@echo "  make clean      - Limpiar cache"

install:
	cd backend && pip install -r requirements.txt

run:
	cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000

dev:
	cd backend && uvicorn app.main:app --reload --port 8000

test:
	cd backend && pytest -v

migrate:
	cd backend && alembic revision --autogenerate -m "$(msg)"

upgrade:
	cd backend && alembic upgrade head

downgrade:
	cd backend && alembic downgrade -1

docker-up:
	docker-compose up -d --build

docker-down:
	docker-compose down

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
