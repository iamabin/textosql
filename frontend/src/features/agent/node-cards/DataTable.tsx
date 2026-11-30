interface DataTableProps {
    columns: string[]
    rows: unknown[][]
    maxRows?: number
}

export function DataTable({columns, rows, maxRows = 20}: DataTableProps) {
    const visibleRows = rows.slice(0, maxRows) //get the first 20
    if (!columns.length) {
        return <p className="text-sm text-slate-500">No table data.</p>
    }
    return (
        <div className="overflow-auto rounded-md border border-slate-200">
            <table className="min-w-full border-collapse text-left text-xs">
                <thead className="bg-slate-100 text-slate-700">
                <tr>
                    {columns.map((column) => (
                        <th key={column} className="border-b border-slate-200 px-3 py-2 font-semibold">
                            {column}
                        </th>
                    ))}
                </tr>
                </thead>
                <tbody className="bg-white">
                {visibleRows.map((row, rowIndex) => (
                    <tr key={rowIndex} className="border-b border-slate-100 last:border-b-0">
                        {columns.map((column, columnIndex) => (
                            <td key={`${column}-${columnIndex}`}
                                className="max-w-80 px-3 py-2 align-top text-slate-700">
                                {String(row[columnIndex] ?? '')}
                            </td>
                        ))}
                    </tr>
                ))}
                </tbody>
            </table>
            {rows.length > visibleRows.length ? (
                <p className="border-t border-slate-200 px-3 py-2 text-xs text-slate-500">
                    Showing {visibleRows.length} of {rows.length} rows.
                </p>
            ) : null}
        </div>
    )
}