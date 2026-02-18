// Componente JSX reutilizable (WebJSX - sin React)
// Se puede importar con: import { DeviceCard } from './components/DeviceCard.jsx'

export function DeviceCard({ device, onAssign, onRelease }) {
  const isAssigned = device.assigned_to_id !== null;

  return (
    <div className="card bg-white shadow-sm border">
      <div className="card-body p-4">
        <div className="flex justify-between items-start">
          <div>
            <h3 className="font-mono font-bold text-lg">{device.code}</h3>
            <span className="badge badge-sm badge-outline">{device.kind}</span>
          </div>
          <div className={`badge ${isAssigned ? 'badge-success' : 'badge-ghost'}`}>
            {isAssigned ? 'Asignado' : 'Disponible'}
          </div>
        </div>

        <div className="mt-2 text-sm text-gray-600">
          {device.brand && <span>{device.brand}</span>}
          {device.brand && device.model && <span> - </span>}
          {device.model && <span>{device.model}</span>}
        </div>

        <div className="card-actions mt-4">
          {isAssigned ? (
            <button
              className="btn btn-warning btn-sm"
              onClick={() => onRelease(device.id)}>
              Liberar
            </button>
          ) : (
            <button
              className="btn btn-primary btn-sm"
              onClick={() => onAssign(device.id)}>
              Asignar
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
