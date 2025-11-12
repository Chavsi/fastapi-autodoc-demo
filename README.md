# AssetKit (baseline)

Proyecto mínimo para probar asignación y liberación de dispositivos,
con FastAPI + SQLAlchemy (SQLite por defecto).

## Cómo correr
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux:
. .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
# Abrí http://127.0.0.1:8000/docs
```

## Variables
- DATABASE_URL (opcional). Ejemplos:
  - `sqlite:///./assetkit.db` (default)
  - `mysql+pymysql://user:pass@host/db?charset=utf8mb4`
  - `postgresql+psycopg2://user:pass@host/db`

## Smoke test
En otra terminal (con el server corriendo):

```bash
# Crear usuario
curl -s -X POST http://127.0.0.1:8000/users -H "Content-Type: application/json" -d '{"company_id":1,"name":"Ana","username":"ana","email":"ana@acme.com"}' | jq

# Crear device
curl -s -X POST http://127.0.0.1:8000/devices -H "Content-Type: application/json" -d '{"company_id":1,"code":"PC-001","kind":"PC","brand":"Dell","model":"Optiplex"}' | jq

# Asignar
curl -s -X POST http://127.0.0.1:8000/devices/1/assign -H "Content-Type: application/json" -d '{"asset_user_id":1}' | jq

# Liberar
curl -s -X POST http://127.0.0.1:8000/devices/1/release | jq

# Logs
curl -s http://127.0.0.1:8000/logs | jq
```
