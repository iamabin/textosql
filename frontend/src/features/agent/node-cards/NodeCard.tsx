import { MarkdownMessage } from '../../../components/MarkdownMessage'
import type { NodeSnapshot } from '../types'
import { DataTable } from './DataTable'
import { JsonBlock, NodeCardShell } from './NodeCardShell'

function EvidenceRecallNodeCard({ snapshot }: { snapshot: NodeSnapshot }) {
  return (
    <NodeCardShell title="Evidence Recall" snapshot={snapshot}>
      <div className="space-y-3">
        <div>
          <h4 className="mb-1 text-xs font-semibold uppercase text-slate-500">Rewrite Query</h4>
          <p className="rounded-md bg-slate-100 p-3 text-sm text-slate-800">
            {String(snapshot.data.rewrite_query ?? '')}
          </p>
        </div>
        <div>
          <h4 className="mb-1 text-xs font-semibold uppercase text-slate-500">Evidence</h4>
          <pre className="max-h-72 overflow-auto rounded-md bg-slate-950 p-3 text-xs text-slate-100">
            {String(snapshot.data.evidence ?? '')}
          </pre>
        </div>
      </div>
    </NodeCardShell>
  )
}

function SchemaRecallNodeCard({ snapshot }: { snapshot: NodeSnapshot }) {
  const tables = (snapshot.data.table_candidates as Array<Record<string, unknown>> | undefined) ?? []
  const columns = (snapshot.data.column_candidates as Array<Record<string, unknown>> | undefined) ?? []
  return (
    <NodeCardShell title="Schema Recall" snapshot={snapshot}>
      <div className="space-y-4">
        <div>
          <h4 className="mb-2 text-xs font-semibold uppercase text-slate-500">Table Candidates</h4>
          <DataTable
            columns={['table_name', 'score', 'content']}
            rows={tables.map((table) => [table.table_name, table.score, table.content])}
          />
        </div>
        <div>
          <h4 className="mb-2 text-xs font-semibold uppercase text-slate-500">Column Candidates</h4>
          <DataTable
            columns={['table_name', 'column_name', 'score', 'content']}
            rows={columns.map((column) => [column.table_name, column.column_name, column.score, column.content])}
          />
        </div>
      </div>
    </NodeCardShell>
  )
}

function TableRelationNodeCard({ snapshot }: { snapshot: NodeSnapshot }) {
  const relation = snapshot.data.table_relation as
    | {
        tables?: Array<Record<string, unknown>>
        columns?: Array<Record<string, unknown>>
        foreign_keys?: Array<Record<string, unknown>>
      }
    | undefined
  const tables = relation?.tables ?? []
  const columns = relation?.columns ?? []
  const foreignKeys = relation?.foreign_keys ?? []
  return (
    <NodeCardShell title="Table Relation" snapshot={snapshot}>
      <div className="space-y-4">
        <DataTable
          columns={['table_name', 'description']}
          rows={tables.map((table) => [table.table_name, table.description])}
        />
        <DataTable
          columns={['table_name', 'column_name', 'data_type', 'description']}
          rows={columns.map((column) => [
            column.table_name,
            column.column_name,
            column.data_type,
            column.description,
          ])}
          maxRows={40}
        />
        {foreignKeys.length ? (
          <DataTable
            columns={['source', 'target']}
            rows={foreignKeys.map((key) => [
              `${key.source_table}.${key.source_column}`,
              `${key.target_table}.${key.target_column}`,
            ])}
          />
        ) : null}
      </div>
    </NodeCardShell>
  )
}

function PlannerNodeCard({ snapshot }: { snapshot: NodeSnapshot }) {
  const plan = snapshot.data.plan as
    | {
        thought_process: string
        execution_plan: Array<{
          step: number
          tool_to_use: string
          tool_parameters: {
            instruction?: string
            summary_and_recommendations?: string
          }
        }>
      }
    | undefined
  if (!plan) {
    return (
      <NodeCardShell title="Planner" snapshot={snapshot}>
        {snapshot.content ? (
          <pre className="rounded-md bg-slate-950 p-3 text-xs text-slate-100">{snapshot.content}</pre>
        ) : (
          <JsonBlock value={snapshot.data} />
        )}
      </NodeCardShell>
    )
  }
  return (
    <NodeCardShell title="Planner" snapshot={snapshot}>
      <div className="space-y-3">
        <p className="text-sm text-slate-700">{plan.thought_process}</p>
        <ol className="space-y-2">
          {plan.execution_plan.map((step) => (
            <li key={`${step.step}`} className="rounded-md border border-slate-200 bg-white p-3">
              <div className="mb-1 flex flex-wrap items-center gap-2">
                <span className="rounded-full bg-blue-100 px-2 py-1 text-xs font-medium text-blue-700">
                  Step {step.step}
                </span>
                <span className="text-xs font-semibold text-slate-700">{step.tool_to_use}</span>
              </div>
              <p className="text-sm text-slate-700">{step.tool_parameters.instruction ?? step.tool_parameters.summary_and_recommendations}</p>
            </li>
          ))}
        </ol>
      </div>
    </NodeCardShell>
  )
}

function SqlGenerationNodeCard({ snapshot }: { snapshot: NodeSnapshot }) {
  const result = snapshot.data.sql_generation_result as { sql?: string; explanation?: string } | undefined
  return (
    <NodeCardShell title="SQL Generation" snapshot={snapshot}>
      <pre className="rounded-md bg-slate-950 p-3 text-xs text-slate-100">{result?.sql ?? snapshot.content}</pre>
      {result?.explanation ? <p className="mt-2 text-sm text-slate-600">{result.explanation}</p> : null}
    </NodeCardShell>
  )
}

function SqlExecutionNodeCard({ snapshot }: { snapshot: NodeSnapshot }) {
  const result = snapshot.data.sql_execution_result as
    | { success?: boolean; columns?: string[]; rows?: unknown[][]; error?: string; sql?: string }
    | undefined
  if (!result) {
    return (
      <NodeCardShell title="SQL Execution" snapshot={snapshot}>
        <JsonBlock value={snapshot.data} />
      </NodeCardShell>
    )
  }
  return (
    <NodeCardShell title="SQL Execution" snapshot={snapshot}>
      <div className="space-y-3">
        {result.sql ? <pre className="rounded-md bg-slate-950 p-3 text-xs text-slate-100">{result.sql}</pre> : null}
        {result.success ? (
          <DataTable columns={result.columns ?? []} rows={result.rows ?? []} />
        ) : (
          <p className="rounded-md bg-red-100 p-3 text-sm text-red-700">{result.error}</p>
        )}
      </div>
    </NodeCardShell>
  )
}

function PythonGenerationNodeCard({ snapshot }: { snapshot: NodeSnapshot }) {
  const result = snapshot.data.python_generation_result as { code?: string; explanation?: string } | undefined
  return (
    <NodeCardShell title="Python Generation" snapshot={snapshot}>
      <pre className="rounded-md bg-slate-950 p-3 text-xs text-slate-100">{result?.code ?? snapshot.content}</pre>
      {result?.explanation ? <p className="mt-2 text-sm text-slate-600">{result.explanation}</p> : null}
    </NodeCardShell>
  )
}

function PythonExecutionNodeCard({ snapshot }: { snapshot: NodeSnapshot }) {
  const result = snapshot.data.python_execution_result as
    | { success?: boolean; stdout?: string; stderr?: string; sandbox?: string }
    | undefined
  if (!result) {
    return (
      <NodeCardShell title="Python Execution" snapshot={snapshot}>
        <JsonBlock value={snapshot.data} />
      </NodeCardShell>
    )
  }
  return (
    <NodeCardShell title="Python Execution" snapshot={snapshot}>
      <div className="space-y-3">
        <div className="flex flex-wrap gap-2 text-xs">
          <span className="rounded-full bg-slate-100 px-2 py-1 text-slate-700">
            sandbox: {result.sandbox || 'unknown'}
          </span>
          <span
            className={`rounded-full px-2 py-1 ${
              result.success ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700'
            }`}
          >
            {result.success ? 'success' : 'failed'}
          </span>
        </div>
        <div>
          <h4 className="mb-1 text-xs font-semibold uppercase text-slate-500">stdout</h4>
          <pre className="max-h-60 overflow-auto rounded-md bg-slate-950 p-3 text-xs text-slate-100">
            {result.stdout || '(empty)'}
          </pre>
        </div>
        {result.stderr ? (
          <div>
            <h4 className="mb-1 text-xs font-semibold uppercase text-slate-500">stderr</h4>
            <pre className="max-h-60 overflow-auto rounded-md bg-red-950 p-3 text-xs text-red-50">
              {result.stderr}
            </pre>
          </div>
        ) : null}
      </div>
    </NodeCardShell>
  )
}

function PythonAnalysisNodeCard({ snapshot }: { snapshot: NodeSnapshot }) {
  const result = snapshot.data.python_result as { summary?: string; data?: unknown } | undefined
  return (
    <NodeCardShell title="Python Analysis" snapshot={snapshot}>
      {result?.summary ? (
        <div className="space-y-3">
          <p className="rounded-md bg-slate-100 p-3 text-sm text-slate-800">{result.summary}</p>
          <JsonBlock value={result.data ?? {}} />
        </div>
      ) : snapshot.content ? (
        <p className="rounded-md bg-slate-100 p-3 text-sm text-slate-800">{snapshot.content}</p>
      ) : (
        <JsonBlock value={snapshot.data.python_result ?? snapshot.data} />
      )}
    </NodeCardShell>
  )
}

function ReportGenerationNodeCard({ snapshot }: { snapshot: NodeSnapshot }) {
  const report = String(snapshot.data.report ?? snapshot.content ?? '')
  return (
    <NodeCardShell title="Report Generation" snapshot={snapshot}>
      <MarkdownMessage markdown={report} />
    </NodeCardShell>
  )
}

// These nodes currently need only a title and their structured result.
const titles: Record<string, string> = {
  FEASIBILITY_ASSESSMENT_NODE: 'Feasibility Assessment',
  HUMAN_FEEDBACK_NODE: 'Human Feedback',
  PLAN_EXECUTE_NODE: 'Plan Execution',
}

export function NodeCard({ snapshot }: { snapshot: NodeSnapshot }) {
  if (snapshot.node === 'EVIDENCE_RECALL_NODE') {
    return <EvidenceRecallNodeCard snapshot={snapshot} />
  }
  if (snapshot.node === 'SCHEME_RECALL_NODE') {
    return <SchemaRecallNodeCard snapshot={snapshot} />
  }
  if (snapshot.node === 'TABLE_RELATION_NODE') {
    return <TableRelationNodeCard snapshot={snapshot} />
  }
  if (snapshot.node === 'PLANNER_NODE') {
    return <PlannerNodeCard snapshot={snapshot} />
  }

  if (snapshot.node === 'SQL_GENERATE_NODE') {
    return <SqlGenerationNodeCard snapshot={snapshot} />
  }
  if (snapshot.node === 'SQL_EXECUTE_NODE') {
    return <SqlExecutionNodeCard snapshot={snapshot} />
  }
  if (snapshot.node === 'PYTHON_GENERATE_NODE') {
    return <PythonGenerationNodeCard snapshot={snapshot} />
  }
  if (snapshot.node === 'PYTHON_EXECUTE_NODE') {
    return <PythonExecutionNodeCard snapshot={snapshot} />
  }
  if (snapshot.node === 'PYTHON_ANALYZE_NODE') {
    return <PythonAnalysisNodeCard snapshot={snapshot} />
  }
  if (snapshot.node === 'REPORT_GENERATOR_NODE') {
    return <ReportGenerationNodeCard snapshot={snapshot} />
  }

  const title = titles[snapshot.node] ?? snapshot.node
  return <NodeCardShell title={title} snapshot={snapshot} />
}