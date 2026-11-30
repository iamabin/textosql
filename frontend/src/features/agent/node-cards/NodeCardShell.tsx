import type {ReactNode} from 'react'

import type {NodeSnapshot} from "../types.ts"

const statusClass = {

    pending: 'border-slate-200 bg-white',
    running: 'border-blue-300 bg-blue-50',
    success: 'border-emerald-300 bg-white',
    error: 'border-red-300 bg-red-50',
    input_required: 'border-amber-300 bg-amber-50',
}

interface NodeCardShellProps {
    title: string
    snapshot: NodeSnapshot
    children?: ReactNode
}

export function NodeCardShell({title, snapshot, children}: NodeCardShellProps) {

    return (
        <section className={`rounded-md border p-4 shadow-sm ${statusClass[snapshot.status]}`}>
            <div className="mb-3 flex items-center justify-between gap-3">
                <h3 className="text-sm font-semibold text-slate-900">{title}</h3>
                <span className="rounded-full bg-slate-100 px-2 py-1 text-xs text-slate-600">{snapshot.status}</span>
            </div>
            {!children && snapshot.content ? <p className="mb-3 text-sm text-slate-700">{snapshot.content}</p> : null}
            {children ?? <JsonBlock value={snapshot.data}/>}
        </section>


    )
}

export function JsonBlock({value}: { value: unknown }) {
    return (
        <pre className="max-h-80 overflow-auto rounded-md bg-slate-950 p-3 text-xs text-slate-100">
            {JSON.stringify(value, null, 2)}
        </pre>
    )
}