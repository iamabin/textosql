import {
    DATA_AGENT_NODE_ORDER,
    type AgentNode,
    type NodeSnapshot,
    type NodeStatus,
} from '../types'

interface TimelineProps {
    snapshots: Partial<Record<AgentNode, NodeSnapshot>>
}

interface TimelineStepProps {
    node: AgentNode
    status: NodeStatus
}

const markerByStatus: Record<NodeStatus, string> = {
    pending: '○',
    running: '◌',
    success: '✓',
    error: '×',
    input_required: '‖',
}

//
function TimelineStep({ node, status }: TimelineStepProps) {
    return (
        <li className="flex min-h-9 items-center gap-2 text-xs text-slate-700">
            <span
                aria-label={status}
                className={
                    status === 'running'
                        ? 'animate-pulse font-semibold text-blue-600'
                        : 'text-slate-500'
                }
            >
                {markerByStatus[status]}
            </span>
            <span className="truncate">{node}</span>
        </li>
    )
}

export function Timeline({ snapshots }: TimelineProps) {
    return (
        <ol className="space-y-1">
            {DATA_AGENT_NODE_ORDER.map((node) => (
                <TimelineStep
                    key={node}
                    node={node}
                    status={snapshots[node]?.status ?? 'pending'}
                />
            ))}
        </ol>
    )
}