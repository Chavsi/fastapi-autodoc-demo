// Componente de tabla genérica (WebJSX)

export function DataTable({ columns, data, emptyMessage = "No hay datos" }) {
  if (!data || data.length === 0) {
    return (
      <div className="text-center text-gray-500 py-8">
        {emptyMessage}
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="table w-full">
        <thead>
          <tr>
            {columns.map(col => (
              <th key={col.key} className={col.className || ''}>
                {col.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.map((row, idx) => (
            <tr key={row.id || idx}>
              {columns.map(col => (
                <td key={col.key} className={col.cellClassName || ''}>
                  {col.render ? col.render(row) : row[col.key]}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// Ejemplo de uso:
// const columns = [
//   { key: 'id', label: 'ID' },
//   { key: 'name', label: 'Nombre' },
//   { key: 'status', label: 'Estado', render: (row) => <Badge>{row.status}</Badge> }
// ];
// <DataTable columns={columns} data={users} />
