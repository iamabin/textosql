import React from 'react'
import ReactDOM from 'react-dom/client'

import '../styles.css'

function AppShell() {
    const apiBaseUrl ='http://127.0.0.1:8000'
    return (
    <main className="mx-auto flex min-h-screen max-w-5xl flex-col gap-4 px-4 py-8">
      <header className="rounded-md border border-slate-200 bg-white p-6 shadow-sm">
        <p className="text-xs font-semibold uppercase tracking-wider text-blue-600">Checkpoint 19</p>
        <h1 className="mt-2 text-3xl font-semibold text-slate-950">Data-Agent</h1>
        <p className="mt-2 text-sm text-slate-600">React application shell is ready.</p>
        <p className="mt-4 text-xs text-slate-500">Agent endpoint: {apiBaseUrl}/a2a/jsonrpc</p>
      </header>
    </main>
  )
}


ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <AppShell />
  </React.StrictMode>,
)