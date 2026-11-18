import type { AgentNode, NodeStatus } from '../types'


const markerByStatus: Record<NodeStatus, string> = {
    pending: '○',
    running: '◌',
    success: '✓',
    error: '×',
    input_required: '‖',



}
interface TimelineStepProps {
  node: AgentNode
  status: NodeStatus
}

export function TimelineStep({node, status}: TimelineStepProps) {
    return (
        <li className="flex min-h-9 items-center gap-2 text-xs text-slate-700">
            <span
              aria-label={status}
              className={status === 'running' ? 'animate-pulse font-semibold text-blue-600' : 'text-slate-500'}
            >
            {markerByStatus[status]}
            </span>
            <span className="truncate">{node}</span>
        </li>
    )
}