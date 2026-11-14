import {fetchEventSource} from '@microsoft/fetch-event-source'
import type {AgentEvent} from './types'

const API_BASE_URL = (
    import.meta.env.VITE_API_BASE_URL
).replace(/\/$/, '')

// Shared HTTP + SSE transport.
async function postStream(
    path: string,
    body: Record<string, unknown>,
    onEvent: (event: AgentEvent) => void,
) {
    let ended = false

    await fetchEventSource(`${API_BASE_URL}${path}`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(body),//JavaScript to json string

        // Keep the stream open when switching browser tabs.
        openWhenHidden: true,
        // When received response
        async onopen(response) {
            // The backend first returns the HTTP status and response headers.
            //The library stores this information in the response.
            if (!response.ok) {
                throw new Error(
                    (await response.text()) || `HTTP ${response.status}`,
                )
            }

            const contentType = response.headers.get('content-type')

            //
            if (contentType === null) {
                throw new Error('Missing Content-Type')
            }

            //
            if (!contentType.includes('text/event-stream')) {
                throw new Error('Not a SSE response')
            }
        },
        // when received sse server sent event
        onmessage(message) {
            if (!message.data) return
            if (ended) throw new Error('Received data after the final event')

            const event = JSON.parse(message.data) as AgentEvent

            if (event.type === 'completed') {
                ended = true
            } else if (event.type === 'error') {
                ended = true
            } else if (event.type === 'node_update') {
                if (event.status === 'input_required') {
                    ended = true
                } else if (event.status === 'error') {
                    ended = true
                }
            }

            onEvent(event)
        },
        // when sse read finished
        onclose() {
            if (!ended) {
                throw new Error('Connection closed before pause, completion or error')
            }
        },

        onerror(error) {
            // Stop instead of automatically repeating the POST request.
            throw error
        },
    })
}

// Start a new task.
export async function streamChat(
    message: string,
    databaseId: string,
    onEvent: (event: AgentEvent) => void,
) {
    await postStream(
        '/api/agent/runs',
        {message, database_id: databaseId},
        onEvent,
    )
}

// Resume a task after human approval or rejection.
export async function confirmPlan(
    threadId: string,
    approved: boolean,
    feedback: string,
    onEvent: (event: AgentEvent) => void,
) {
    await postStream(
        `/api/agent/runs/${encodeURIComponent(threadId)}/resume`,
        {approved, feedback},
        onEvent,
    )
}