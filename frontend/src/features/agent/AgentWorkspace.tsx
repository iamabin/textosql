import {useMemo, useState} from 'react'

import {confirmPlan, streamChat} from './api'
import {HumanReviewPanel} from './HumanReviewPanel'
import {Timeline} from './timeline/Timeline'
import {NodeCard} from './node-cards/NodeCard'

import {DATA_AGENT_NODE_ORDER, type AgentEvent, type AgentNode, type NodeEvent, type NodeSnapshot} from './types'

const sampleQuestion =
    'What is the highest percentage of K-12 students eligible for free meals among schools in Alameda County?'

const databaseOptions = [
    'california_schools',
    'toxicology',
    'european_football_2',
    'student_club',
    'debit_card_specializing',
    'card_games',
    'formula_1',
    'thrombosis_prediction',
    'codebase_community',
    'financial',
] as const

const downstreamExecutionNodes: AgentNode[] = [
    'HUMAN_FEEDBACK_NODE',
    'PLAN_EXECUTE_NODE',
    'SQL_GENERATE_NODE',
    'SQL_EXECUTE_NODE',
    'PYTHON_GENERATE_NODE',
    'PYTHON_EXECUTE_NODE',
    'PYTHON_ANALYZE_NODE',
    'REPORT_GENERATOR_NODE',
]

function foldNodeEvent(
    current: Partial<Record<AgentNode, NodeSnapshot>>,
    event: NodeEvent,
): Partial<Record<AgentNode, NodeSnapshot>> {
    const existing = current[event.node]
    let content = event.content
    let data = event.data

    if (
        existing &&
        existing.status === 'running' &&
        event.status === 'running' &&
        event.content !== ''
    ) {
        content = existing.content + event.content
        data = {
            ...existing.data,
            ...event.data,
        }
    }

    const next: NodeSnapshot = {
        node: event.node,
        status: event.status,
        content: content,
        data: data,
    }

    return {
        ...current,
        [event.node]: next,
    }
}

export function AgentWorkspace() {
    const [message, setMessage] = useState(sampleQuestion)
    const [databaseId, setDatabaseId] = useState<(typeof databaseOptions)[number]>('california_schools')
    const [threadId, setThreadId] = useState<string>()
    const [running, setRunning] = useState(false)
    const [waitingForInput, setWaitingForInput] = useState(false)
    const [errorMessage, setErrorMessage] = useState<string>()
    const [snapshots, setSnapshots] = useState<Partial<Record<AgentNode, NodeSnapshot>>>({})

    const orderedSnapshots = useMemo(
        () => DATA_AGENT_NODE_ORDER.map((node) => snapshots[node]).filter(Boolean) as NodeSnapshot[],
        [snapshots],
    )

    function handleEvent(event: AgentEvent) {
        if (event.type === 'node_update') {

            const nextThreadId = typeof event.data.thread_id === 'string' ? event.data.thread_id : undefined
            if (nextThreadId) setThreadId(nextThreadId)
            setWaitingForInput(event.status === 'input_required')
            if (event.status === 'error') {
                setErrorMessage(event.content)
            }
            setSnapshots((current) => {
                const updated = foldNodeEvent(current, event)
                if (event.node === 'PLANNER_NODE' && event.status === 'success') {
                    downstreamExecutionNodes.forEach((node) => {
                        delete updated[node]
                    })
                }
                return updated
            })
            return
        }
        if (event.type === 'completed') {
            setThreadId(event.thread_id)
            setWaitingForInput(false)
            setRunning(false)
            setErrorMessage(undefined)
            return
        }
        if (event.type === 'error') {
            setWaitingForInput(false)
            setErrorMessage(event.message)
        }
    }

    async function submit() {
        setRunning(true)
        setWaitingForInput(false)
        setErrorMessage(undefined)
        setSnapshots({})
        setThreadId(undefined)

        try {
            await streamChat(message, databaseId, handleEvent)
        } catch (error) {
            setErrorMessage(error instanceof Error ? error.message : String(error))
        } finally {
            setRunning(false)
        }
    }

    async function submitConfirmation(approved: boolean, feedback: string) {
        if (!threadId) return
        setRunning(true)
        setWaitingForInput(false)
        setErrorMessage(undefined)
        try {
            await confirmPlan(threadId, approved, feedback, handleEvent)
        } catch (error) {
            setErrorMessage(error instanceof Error ? error.message : String(error))
        } finally {
            setRunning(false)
        }
    }

    return (
        <main className="mx-auto flex min-h-screen max-w-7xl flex-col gap-5 px-4 py-5 lg:px-6">
            <header className="flex flex-col gap-2 border-b border-slate-200 pb-4">
                <h1 className="text-2xl font-semibold text-slate-950">Data-Agent</h1>
                <p className="text-sm text-slate-600">Turn your requirements to SQL</p>
            </header>

            <section className="grid gap-4 lg:grid-cols-[280px_minmax(0,1fr)]">
                <aside className="rounded-md border border-slate-200 bg-white p-4 shadow-sm">
                    <Timeline snapshots={snapshots}/>
                </aside>

                <div className="space-y-4">
                    <section className="rounded-md border border-slate-200 bg-white p-4 shadow-sm">
                        <div className="mb-3 grid gap-3 md:grid-cols-[1fr_240px_auto]">
              <textarea
                  className="min-h-20 resize-none rounded-md border border-slate-300 p-3 text-sm outline-none focus:border-blue-500"
                  value={message}
                  onChange={(event) => setMessage(event.target.value)}
              />
                            <select
                                aria-label="database"
                                className="h-11 rounded-md border border-slate-300 bg-white px-3 text-sm outline-none focus:border-blue-500"
                                value={databaseId}
                                onChange={(event) => setDatabaseId(event.target.value as (typeof databaseOptions)[number])}
                            >
                                {databaseOptions.map((database) => (
                                    <option key={database} value={database}>
                                        {database}
                                    </option>
                                ))}
                            </select>
                            <button
                                className="inline-flex h-11 items-center justify-center gap-2 rounded-md bg-blue-600 px-4 text-sm font-medium text-white disabled:opacity-60"
                                type="button"
                                disabled={running || !message.trim()}
                                onClick={submit}
                                title="Send question"
                            >
                                Send
                            </button>
                        </div>
                        {threadId ? <p className="text-xs text-slate-500">thread_id: {threadId}</p> : null}
                        {errorMessage ? (
                            <div
                                className="mt-3 rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
                                {errorMessage}
                            </div>
                        ) : null}
                    </section>

                    {waitingForInput ? (
                        <HumanReviewPanel disabled={running} onSubmit={submitConfirmation}/>
                    ) : null}

                    <div className="space-y-3">
                        {orderedSnapshots.map((snapshot) => (
                            <NodeCard key={snapshot.node} snapshot={snapshot}/>
                        ))}
                    </div>
                </div>
            </section>
        </main>
    )
}
