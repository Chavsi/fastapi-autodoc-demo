from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional, Literal, Dict
from datetime import datetime

from fastapi.responses import JSONResponse, PlainTextResponse, HTMLResponse
import io, csv
from pathlib import Path
import json

app = FastAPI(title="AssetKit Mini", version="0.3.0")

# ======== In-memory "DB" ========
users: Dict[int, dict] = {}
devices: Dict[int, dict] = {}
logs: Dict[int, dict] = {}
user_seq = 1
device_seq = 1
log_seq = 1
item_id_seq = 1  # para el log (simple global)

# ======== Persistencia en disco ========
DATA_DIR = Path("data"); DATA_DIR.mkdir(exist_ok=True)
LOGS_PATH    = DATA_DIR / "logs.json"
USERS_PATH   = DATA_DIR / "users.json"
DEVICES_PATH = DATA_DIR / "devices.json"

def _safe_load_json(path: Path, default):
    try:
        if path.exists():
            txt = path.read_text(encoding="utf-8").strip()
            return json.loads(txt if txt else "[]")
    except Exception as e:
        print("WARN: couldn't load", path.name, ":", e)
    return default

_saved_logs = _safe_load_json(LOGS_PATH, [])
for row in _saved_logs: logs[row["id"]] = row
if logs:
    log_seq = max(logs.keys()) + 1
    item_id_seq = max(x["item_id"] for x in logs.values()) + 1

_saved_users = _safe_load_json(USERS_PATH, [])
for u in _saved_users: users[u["id"]] = u
if users: user_seq = max(users.keys()) + 1

_saved_devices = _safe_load_json(DEVICES_PATH, [])
for d in _saved_devices: devices[d["id"]] = d
if devices: device_seq = max(devices.keys()) + 1

def _persist_logs():
    try:
        payload = sorted(logs.values(), key=lambda r: r["id"])
        LOGS_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as e:
        print("WARN: couldn't persist logs:", e)

def _persist_users():
    try:
        payload = sorted(users.values(), key=lambda r: r["id"])
        USERS_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as e:
        print("WARN: couldn't persist users:", e)

def _persist_devices():
    try:
        payload = sorted(devices.values(), key=lambda r: r["id"])
        DEVICES_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception as e:
        print("WARN: couldn't persist devices:", e)

# ======== Modelos ========
class UserIn(BaseModel):
    company_id: int
    name: str
    username: str
    email: str

class DeviceIn(BaseModel):
    company_id: int
    code: str
    kind: Literal["PC", "Celular", "Periferico"]
    brand: Optional[str] = None
    model: Optional[str] = None

class AssignPayload(BaseModel):
    asset_user_id: int

ACTION_BADGE = { "assign": "🟢 assign", "release": "⚪ release" }

def get_user_name(uid: Optional[int]) -> Optional[str]:
    if uid and uid in users:
        return users[uid]["name"]
    return None

# ======== Rutas ========
@app.get("/health")
def health():
    return {"status": "ok", "time": datetime.utcnow().isoformat()}

@app.post("/users")
def create_user(payload: UserIn):
    global user_seq
    uid = user_seq
    users[uid] = {
        "id": uid,
        "company_id": payload.company_id,
        "name": payload.name,
        "username": payload.username,
        "email": payload.email,
        "created_at": datetime.utcnow().isoformat()
    }
    user_seq += 1
    _persist_users()
    return users[uid]

@app.post("/devices")
def create_device(payload: DeviceIn):
    global device_seq
    did = device_seq
    devices[did] = {
        "id": did,
        "company_id": payload.company_id,
        "code": payload.code,
        "kind": payload.kind,
        "brand": payload.brand,
        "model": payload.model,
        "asset_user_id": None,
        "assignment_date": None,
        "created_at": datetime.utcnow().isoformat(),
    }
    device_seq += 1
    _persist_devices()
    return devices[did]

def write_assign_log(*, company_id: int, dev: dict, action: Literal["assign","release"], new_user_id: Optional[int], prev_user_id: Optional[int]):
    global log_seq, item_id_seq
    lid = log_seq
    item_id = item_id_seq
    log_entry = {
        "id": lid,
        "company_id": company_id,
        "item_id": item_id,
        "device_type": dev["kind"],
        "device_id": dev["id"],
        "code": dev.get("code"),
        "prev_asset_user_id": prev_user_id,
        "asset_user_id": new_user_id,
        "action": action,
        "timestamp": datetime.utcnow().isoformat(),
        "note": None,
        "label": f"[{action.upper()}] {dev['kind']} {item_id}",
        "from_user": get_user_name(prev_user_id),
        "to_user": get_user_name(new_user_id),
        "action_badge": ACTION_BADGE[action],
    }
    logs[lid] = log_entry
    log_seq += 1
    item_id_seq += 1
    _persist_logs()
    return log_entry

@app.post("/devices/{device_id}/assign")
def assign_device(device_id: int, payload: AssignPayload):
    if device_id not in devices:
        raise HTTPException(status_code=404, detail="device not found")
    dev = devices[device_id]
    prev = dev["asset_user_id"]
    if payload.asset_user_id not in users:
        raise HTTPException(status_code=400, detail="asset_user_id not found")
    dev["asset_user_id"] = payload.asset_user_id
    dev["assignment_date"] = datetime.utcnow().isoformat()
    write_assign_log(company_id=dev["company_id"], dev=dev, action="assign", new_user_id=payload.asset_user_id, prev_user_id=prev)
    _persist_devices()
    return {"ok": True, "device": dev}

@app.post("/devices/{device_id}/release")
def release_device(device_id: int):
    if device_id not in devices:
        raise HTTPException(status_code=404, detail="device not found")
    dev = devices[device_id]
    prev = dev["asset_user_id"]
    dev["asset_user_id"] = None
    dev["assignment_date"] = None
    write_assign_log(company_id=dev["company_id"], dev=dev, action="release", new_user_id=None, prev_user_id=prev)
    _persist_devices()
    return {"ok": True, "device": dev}

@app.get("/logs")
def list_logs():
    return sorted(logs.values(), key=lambda r: r["id"], reverse=True)

# ======== Export ========
@app.get("/export/logs.json")
def export_logs_json():
    data = sorted(logs.values(), key=lambda r: r["id"])
    return JSONResponse(data)

@app.get("/export/logs.csv")
def export_logs_csv():
    data = sorted(logs.values(), key=lambda r: r["id"])
    fieldnames = ["id","company_id","item_id","device_type","device_id","code",
                  "prev_asset_user_id","asset_user_id","action","timestamp","note",
                  "label","from_user","to_user","action_badge"]
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=fieldnames)
    w.writeheader()
    w.writerows(data)
    return PlainTextResponse(out.getvalue(), media_type="text/csv")

# ======== Semáforo ========
@app.get("/status")
def status():
    return {
        "users": len(users),
        "devices": len(devices),
        "logs": len(logs),
        "export_json": "/export/logs.json",
        "export_csv": "/export/logs.csv",
        "docs": "/docs",
    }

# ======== UI simple (botones) ========
@app.get("/", response_class=HTMLResponse)
def home():
    return """
<!doctype html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>AssetKit Mini</title>
  <style>
    body{font-family:Arial,Segoe UI,Tahoma;max-width:900px;margin:32px auto;padding:0 16px}
    h1{margin:0 0 8px}
    .row{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}
    button,a.btn{padding:10px 14px;border:1px solid #ddd;border-radius:10px;background:#f7f7f7;cursor:pointer;text-decoration:none;color:#111}
    button:hover,a.btn:hover{background:#eee}
    table{width:100%;border-collapse:collapse;margin-top:16px}
    th,td{border:1px solid #ddd;padding:8px;text-align:left;font-size:14px}
    th{background:#fafafa}
    .badge{display:inline-block;padding:2px 8px;border-radius:999px;border:1px solid #ddd;background:#fff}
    #status{font-size:14px;color:#333;margin:8px 0}
  </style>
</head>
<body>
  <h1>AssetKit Mini</h1>
  <div id="status">Cargando estado…</div>

  <div class="row">
    <button onclick="seed()">➕ Crear demo (user+device+assign/release)</button>
    <a class="btn" href="/export/logs.json" target="_blank">⬇ Export JSON</a>
    <a class="btn" href="/export/logs.csv"  target="_blank">⬇ Export CSV</a>
    <button onclick="refresh()">🔄 Refrescar tabla</button>
    <a class="btn" href="/docs" target="_blank">📖 API Docs</a>
  </div>

  <table id="tbl">
    <thead>
      <tr>
        <th>ID</th><th>Item</th><th>Device</th><th>Code</th>
        <th>From</th><th>To</th><th>Action</th><th>Time</th>
      </tr>
    </thead>
    <tbody></tbody>
  </table>

<script>
async function loadStatus(){
  try{
    const r = await fetch('/status'); const s = await r.json();
    document.getElementById('status').innerText =
      `Usuarios: ${s.users} | Dispositivos: ${s.devices} | Logs: ${s.logs}`;
  }catch(e){ document.getElementById('status').innerText = 'Sin estado'; }
}
async function refresh(){
  const r = await fetch('/logs'); const data = await r.json();
  const tb = document.querySelector('#tbl tbody'); tb.innerHTML='';
  for(const row of data){
    const tr = document.createElement('tr');
    tr.innerHTML = `
      <td>${row.id}</td>
      <td>${row.item_id}</td>
      <td>${row.device_type} #${row.device_id}</td>
      <td>${row.code??''}</td>
      <td>${row.from_user??''}</td>
      <td>${row.to_user??''}</td>
      <td><span class="badge">${row.action_badge}</span></td>
      <td>${row.timestamp}</td>`;
    tb.appendChild(tr);
  }
  loadStatus();
}
async function seed(){
  // crea un user y un device, asigna y libera, del lado servidor (endpoint abajo)
  await fetch('/demo/seed', {method:'POST'});
  refresh();
}
window.addEventListener('load', ()=>{ refresh(); });
</script>
</body></html>
    """

@app.post("/demo/seed")
def demo_seed():
    # crea un usuario y un dispositivo, luego assign+release
    global user_seq, device_seq
    uid = user_seq
    users[uid] = {
        "id": uid, "company_id": 1, "name": f"Ana {uid}", "username": f"ana{uid}",
        "email": f"ana{uid}@acme.com", "created_at": datetime.utcnow().isoformat()
    }
    user_seq += 1
    _persist_users()

    did = device_seq
    devices[did] = {
        "id": did, "company_id": 1, "code": f"PC-{did:03d}", "kind": "PC",
        "brand": None, "model": None, "asset_user_id": None,
        "assignment_date": None, "created_at": datetime.utcnow().isoformat()
    }
    device_seq += 1
    _persist_devices()

    dev = devices[did]
    prev = dev["asset_user_id"]
    dev["asset_user_id"] = uid
    dev["assignment_date"] = datetime.utcnow().isoformat()
    write_assign_log(company_id=dev["company_id"], dev=dev, action="assign", new_user_id=uid, prev_user_id=prev)
    _persist_devices()

    prev = dev["asset_user_id"]
    dev["asset_user_id"] = None
    dev["assignment_date"] = None
    write_assign_log(company_id=dev["company_id"], dev=dev, action="release", new_user_id=None, prev_user_id=prev)
    _persist_devices()

    return {"ok": True, "users": len(users), "devices": len(devices), "logs": len(logs)}

# ==== EXTRAS: backup ZIP, reset total, y demo masiva =====
from fastapi.responses import FileResponse
from shutil import make_archive
from datetime import datetime as _dt
import os

@app.get("/export/snapshot.zip")
def export_snapshot_zip():
    backup_dir = Path("backup"); backup_dir.mkdir(exist_ok=True)
    stamp = _dt.utcnow().strftime("%Y%m%d_%H%M%S")
    base = backup_dir / f"assetkit_{stamp}"
    # empaqueta carpeta data + archivos útiles
    # (make_archive añade .zip automáticamente)
    # si quieres incluir app/main.py y requirements, los copiamos temporalmente:
    tmp_list = []
    try:
        # crea zip con carpeta data completa
        make_archive(str(base), "zip", root_dir=".", base_dir="data")
        # añade archivos sueltos al zip (simple: los ponemos junto a data antes de zip? ya zippeamos data)
        # así que hacemos un zip “extra” de app y requirements:
        # para simplificar, solo devolvemos el zip de data (suficiente para recuperar):
        pass
    finally:
        for p in tmp_list:
            try: os.remove(p)
            except: pass
    return FileResponse(path=f"{base}.zip", filename=f"assetkit_snapshot_{stamp}.zip")

@app.post("/reset")
def reset_all():
    global users, devices, logs, user_seq, device_seq, log_seq, item_id_seq
    users.clear(); devices.clear(); logs.clear()
    user_seq = device_seq = log_seq = item_id_seq = 1
    # sobrescribe los JSON con listas vacías
    for p in [USERS_PATH, DEVICES_PATH, LOGS_PATH]:
        p.parent.mkdir(exist_ok=True)
        p.write_text("[]", encoding="utf-8")
    return {"ok": True, "msg": "todo limpio"}

@app.post("/demo/fill")
def demo_fill(count: int = 50):
    """Genera N usuarios, N dispositivos y N*2 logs (assign+release)."""
    global user_seq, device_seq
    created = 0
    for i in range(count):
        uid = user_seq
        users[uid] = {
            "id": uid, "company_id": 1,
            "name": f"Ana {uid}", "username": f"ana{uid}",
            "email": f"ana{uid}@acme.com",
            "created_at": datetime.utcnow().isoformat(),
        }
        user_seq += 1
        did = device_seq
        devices[did] = {
            "id": did, "company_id": 1,
            "code": f"PC-{did:03d}", "kind": "PC",
            "brand": None, "model": None,
            "asset_user_id": None, "assignment_date": None,
            "created_at": datetime.utcnow().isoformat(),
        }
        device_seq += 1
        # assign + release para el log
        devices[did]["asset_user_id"] = uid
        devices[did]["assignment_date"] = datetime.utcnow().isoformat()
        write_assign_log(company_id=1, dev=devices[did], action="assign",
                         new_user_id=uid, prev_user_id=None)
        devices[did]["asset_user_id"] = None
        devices[did]["assignment_date"] = None
        write_assign_log(company_id=1, dev=devices[did], action="release",
                         new_user_id=None, prev_user_id=uid)
        created += 1
    _persist_users(); _persist_devices()
    return {"ok": True, "users_created": created, "devices_created": created, "logs": len(logs)}
