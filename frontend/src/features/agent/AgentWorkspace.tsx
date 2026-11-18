import {useState} from "react" //re-render when value changed

import {streamChat} from './api'
import type {AgentEvent} from './types'

const sampleQuestion =
    'What is the highest percentage of K-12 students eligible for free meals among schools in Alameda County?'

export function AgentWorkspace() {
    const [message, setMessage] = useState(sampleQuestion)
    const [databaseId, setDatabaseId] = useState('california_schools')
    const [events, setEvents] = useState<AgentEvent[]>([]) // AgentEvent type array
    const [running, setRunning] = useState(false)
    const [errorMessage, setErrorMessage] = useState<string>()

    async function submit() {
        setRunning(true)
        setErrorMessage(undefined)
        setEvents([])
        try {
            await streamChat(
                message,
                databaseId,
                (event) => {
                    setEvents(
                        (current) => [...current, event]
                    )
                }
            )
        } catch (error) {
            setErrorMessage(error instanceof Error ? error.message : String(error))
        } finally {
            setRunning(false)
        }

    }

    return (
        <main className="mx-auto flex min-h-screen max-w-5xl flex-col gap-5 px-4 py-5">
            <header className="border-b border-slate-200 pb-4">
                <h1 className="text-2xl font-semibold text-slate-950">Data-Agent</h1>
                <p className="text-sm text-slate-600">HTTP + SSE event workspace</p>
            </header>
            <section className="rounded-md border border-slate-200 bg-white p-4 shadow-sm">
                <div className="grid gap-3 md:grid-cols-[1fr_220px_auto]">
                    <textarea
                          aria-label="question"
                          className="min-h-20 resize-none rounded-md border border-slate-300 p-3 text-sm"
                          value={message}
                          onChange={(event) => setMessage(event.target.value)}
                    />
                    <input
                        aria-label="database"
                        className="h-11 rounded-md border border-slate-300 px-3 text-sm"
                        value={databaseId}
                        onChange={(event) => setDatabaseId(event.target.value)}
                    />
                    <button
                        className="h-11 rounded-md bg-blue-600 px-4 text-sm font-medium text-white disabled:opacity-60"
                        type="button"
                        disabled={running || !message.trim()}
                        onClick={submit}
                    >
                        {running ? 'receiving…' : 'sending question'}
                    </button>
                </div>
                {errorMessage ? <p className="mt-3 text-sm text-red-700">{errorMessage}</p> : null}
            </section>
            <section className="space-y-2">
                <h2 className="text-sm font-semibold text-slate-800">orignal event（{events.length}）</h2>
                {events.map((event, index) => ( // event auto get each value from events one by one
                    <pre key={index} className="overflow-auto rounded-md bg-slate-950 p-3 text-xs text-slate-100">
                        {JSON.stringify(event, null, 2)}
                    </pre>
                ))}
            </section>
        </main>
    )
}
