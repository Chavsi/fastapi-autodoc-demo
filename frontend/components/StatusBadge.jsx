// Componente de badge de estado (WebJSX)

export function StatusBadge({ type, count, label }) {
  const colors = {
    users: 'badge-primary',
    devices: 'badge-secondary',
    logs: 'badge-accent',
    default: 'badge-ghost'
  };

  return (
    <div className={`badge ${colors[type] || colors.default} gap-2`}>
      <span className="font-bold">{count}</span>
      <span>{label}</span>
    </div>
  );
}

export function StatusBar({ stats }) {
  return (
    <div className="flex gap-3 flex-wrap">
      <StatusBadge type="users" count={stats.users} label="usuarios" />
      <StatusBadge type="devices" count={stats.devices} label="dispositivos" />
      <StatusBadge type="logs" count={stats.logs} label="logs" />
    </div>
  );
}
