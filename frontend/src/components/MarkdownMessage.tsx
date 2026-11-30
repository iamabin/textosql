import {isValidElement, type ReactNode} from 'react'
import ReactMarkdown, {type Components} from 'react-markdown'
import remarkGfm from 'remark-gfm'
import ReactECharts from 'echarts-for-react'
import type {EChartsOption} from 'echarts'

interface MarkdownMessageProps {
    markdown: string
}

function ChartBlock({source}: { source: string }) {
    let option: EChartsOption // define variable option to save the ECharts code type

    try {
        const parsed: unknown = JSON.parse(source) //JSON.parse converts a JSON string into a JavaScript value.
        if (parsed === null || typeof parsed !== 'object' || Array.isArray(parsed)) {
            throw new Error('Chart options must be a JSON object')
        }
        option = parsed as EChartsOption // treat parsed as EChartsOption
    } catch {
        return <pre><code>{source}</code></pre>
    }

    return (
        <ReactECharts
            option={option}
            notMerge
            opts={{renderer: 'svg'}}
            style={{height: 320, width: '100%'}}
        />
    )
}

const components: Components = {
    // get the children under pre tag and replace pre
    pre({children}) {
        //isValidElement: check if children is valid react element
        //if valid then children could have className children arrtibute
        if (isValidElement<{ className?: string; children?: ReactNode }>(children)) {
            if (children.props.className === 'language-echarts') {
                return <ChartBlock source={String(children.props.children ?? '')}/>
            }
        }
        return <pre>{children}</pre>
    },
}

export function MarkdownMessage({markdown}: MarkdownMessageProps) {
    return (
        <div className="prose prose-sm max-w-none">
            {/*remarkGfm: Add tables, strikeouts, and other Markdown syntax elements
            components: customize the specific tag
            */}
            <ReactMarkdown remarkPlugins={[remarkGfm]} components={components}>
                {markdown}
            </ReactMarkdown>
        </div>
    )
}