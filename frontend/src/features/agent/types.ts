export const DATA_AGENT_NODE_ORDER = [
  'EVIDENCE_RECALL_NODE',
  'SCHEME_RECALL_NODE',
  'TABLE_RELATION_NODE',
  'FEASIBILITY_ASSESSMENT_NODE',
  'PLANNER_NODE',
  'HUMAN_FEEDBACK_NODE',
  'PLAN_EXECUTE_NODE',
  'SQL_GENERATE_NODE',
  'SQL_EXECUTE_NODE',
  'PYTHON_GENERATE_NODE',
  'PYTHON_EXECUTE_NODE',
  'PYTHON_ANALYZE_NODE',
  'REPORT_GENERATOR_NODE',
] as const // convert to readonly tuple

export const DATA_AGENT_STATUS =[
    'pending' ,
    'running' ,
    'success' ,
    'error' ,
    'input_required'


] as const
// type:
export type AgentNode = (typeof DATA_AGENT_NODE_ORDER)[number]
// equal to export type NodeStatus = 'pending' | 'running' | 'success' | 'error' | 'input_required'
export type NodeStatus = (typeof DATA_AGENT_STATUS)[number]


export interface NodeEvent {
    type: "node_update"
    node: AgentNode
    status:NodeStatus
    content:string
    data:Record<string,unknown> // record = python dict
}
//Specify what attributes an object must have, and what type each attribute should be.
export interface CompletedEvent {
  type: 'completed'
  thread_id: string
  report?: string//Optional Property）
}

export type AgentEvent = NodeEvent | CompletedEvent | { type: 'error'; message: string }

export interface NodeSnapshot {
    node: AgentNode
    status: NodeStatus
    content: string
    data: Record<string, unknown>
}