// ============================================
// AssetKit Frontend - WebJSX + HTMX + Tailwind
// ============================================

const API_BASE = '/api';

// ============ Tab Navigation ============
document.querySelectorAll('.tab').forEach(tab => {
  tab.addEventListener('click', () => {
    // Update active tab
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('tab-active'));
    tab.classList.add('tab-active');

    // Show/hide panels
    const targetPanel = tab.dataset.tab + '-panel';
    document.querySelectorAll('#main-content > section').forEach(panel => {
      panel.classList.toggle('hidden', panel.id !== targetPanel);
    });
  });
});

// ============ Modal Functions ============
function openModal(id) {
  document.getElementById(id).classList.add('modal-open');
}

function closeModal(id) {
  document.getElementById(id).classList.remove('modal-open');
  // Reset form
  const form = document.querySelector(`#${id} form`);
  if (form) form.reset();
}

// Close modal on backdrop click
document.querySelectorAll('.modal').forEach(modal => {
  modal.addEventListener('click', (e) => {
    if (e.target === modal) {
      modal.classList.remove('modal-open');
    }
  });
});

// ============ Assign Device ============
async function openAssignModal(deviceId) {
  document.getElementById('assign-device-id').value = deviceId;

  // Load users for select
  try {
    const res = await fetch(`${API_BASE}/users`);
    const users = await res.json();
    const select = document.getElementById('assign-user-select');
    select.innerHTML = users.map(u =>
      `<option value="${u.id}">${u.name} (${u.username})</option>`
    ).join('');
  } catch (err) {
    console.error('Error loading users:', err);
  }

  openModal('assign-modal');
}

document.getElementById('assign-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const deviceId = document.getElementById('assign-device-id').value;
  const userId = document.getElementById('assign-user-select').value;

  try {
    await fetch(`${API_BASE}/devices/${deviceId}/assign`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ user_id: parseInt(userId) })
    });
    closeModal('assign-modal');
    htmx.trigger('#devices-table', 'refresh');
  } catch (err) {
    console.error('Error assigning:', err);
  }
});

async function releaseDevice(deviceId) {
  if (!confirm('¿Liberar este dispositivo?')) return;

  try {
    await fetch(`${API_BASE}/devices/${deviceId}/release`, { method: 'POST' });
    htmx.trigger('#devices-table', 'refresh');
  } catch (err) {
    console.error('Error releasing:', err);
  }
}

// ============ Load Status ============
async function loadStatus() {
  try {
    const res = await fetch(`${API_BASE}/status`);
    const data = await res.json();
    document.getElementById('user-count').textContent = data.users || 0;
    document.getElementById('device-count').textContent = data.devices || 0;
    document.getElementById('log-count').textContent = data.logs || 0;
  } catch (err) {
    console.error('Error loading status:', err);
  }
}

// ============ HTMX Extensions ============
// Custom HTMX extension for rendering tables
htmx.defineExtension('render-table', {
  onEvent: function(name, evt) {
    if (name === 'htmx:beforeSwap') {
      // Transform JSON to HTML table
      try {
        const data = JSON.parse(evt.detail.serverResponse);
        evt.detail.serverResponse = renderTable(data, evt.detail.target.id);
      } catch (e) {
        // Not JSON, use as-is
      }
    }
  }
});

// ============ Table Renderers ============
function renderDevicesTable(devices) {
  if (!devices.length) {
    return `<div class="text-center text-gray-500 py-8">No hay dispositivos</div>`;
  }

  return `
    <table class="table w-full">
      <thead>
        <tr>
          <th>Código</th>
          <th>Tipo</th>
          <th>Marca</th>
          <th>Modelo</th>
          <th>Asignado a</th>
          <th>Acciones</th>
        </tr>
      </thead>
      <tbody>
        ${devices.map(d => `
          <tr>
            <td><span class="font-mono">${d.code}</span></td>
            <td><span class="badge badge-sm">${d.kind}</span></td>
            <td>${d.brand || '-'}</td>
            <td>${d.model || '-'}</td>
            <td>
              ${d.assigned_to_id
                ? `<span class="badge badge-success badge-sm">Usuario #${d.assigned_to_id}</span>`
                : `<span class="text-gray-400">-</span>`
              }
            </td>
            <td>
              ${d.assigned_to_id
                ? `<button class="btn btn-ghost btn-xs" onclick="releaseDevice(${d.id})">Liberar</button>`
                : `<button class="btn btn-ghost btn-xs" onclick="openAssignModal(${d.id})">Asignar</button>`
              }
            </td>
          </tr>
        `).join('')}
      </tbody>
    </table>
  `;
}

function renderUsersTable(users) {
  if (!users.length) {
    return `<div class="text-center text-gray-500 py-8">No hay usuarios</div>`;
  }

  return `
    <table class="table w-full">
      <thead>
        <tr>
          <th>ID</th>
          <th>Nombre</th>
          <th>Username</th>
          <th>Email</th>
          <th>Creado</th>
        </tr>
      </thead>
      <tbody>
        ${users.map(u => `
          <tr>
            <td>${u.id}</td>
            <td>${u.name}</td>
            <td><span class="font-mono">@${u.username}</span></td>
            <td>${u.email}</td>
            <td class="text-sm text-gray-500">${formatDate(u.created_at)}</td>
          </tr>
        `).join('')}
      </tbody>
    </table>
  `;
}

function renderLogsTable(logs) {
  if (!logs.length) {
    return `<div class="text-center text-gray-500 py-8">No hay logs</div>`;
  }

  return `
    <table class="table w-full">
      <thead>
        <tr>
          <th>ID</th>
          <th>Dispositivo</th>
          <th>Acción</th>
          <th>De</th>
          <th>A</th>
          <th>Fecha</th>
        </tr>
      </thead>
      <tbody>
        ${logs.map(l => `
          <tr>
            <td>${l.id}</td>
            <td>Device #${l.device_id}</td>
            <td>
              <span class="badge ${l.action === 'assign' ? 'badge-success' : 'badge-warning'} badge-sm">
                ${l.action === 'assign' ? '🟢 Asignado' : '⚪ Liberado'}
              </span>
            </td>
            <td>${l.from_user_id ? `#${l.from_user_id}` : '-'}</td>
            <td>${l.to_user_id ? `#${l.to_user_id}` : '-'}</td>
            <td class="text-sm text-gray-500">${formatDate(l.timestamp)}</td>
          </tr>
        `).join('')}
      </tbody>
    </table>
  `;
}

// ============ Utils ============
function formatDate(dateStr) {
  if (!dateStr) return '-';
  const d = new Date(dateStr);
  return d.toLocaleDateString('es-ES', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
}

// ============ HTMX Response Handlers ============
document.body.addEventListener('htmx:beforeSwap', function(evt) {
  const target = evt.detail.target;

  // Parse JSON and render appropriate table
  try {
    const data = JSON.parse(evt.detail.serverResponse);

    if (target.id === 'devices-table') {
      evt.detail.serverResponse = renderDevicesTable(data);
    } else if (target.id === 'users-table') {
      evt.detail.serverResponse = renderUsersTable(data);
    } else if (target.id === 'logs-table') {
      evt.detail.serverResponse = renderLogsTable(data);
    }
  } catch (e) {
    // Not JSON, use response as-is
  }
});

// Refresh tables after mutations
document.body.addEventListener('htmx:afterRequest', function(evt) {
  if (evt.detail.successful && ['POST', 'PUT', 'DELETE'].includes(evt.detail.requestConfig.verb)) {
    loadStatus();
  }
});

// ============ Init ============
document.addEventListener('DOMContentLoaded', () => {
  loadStatus();
});
