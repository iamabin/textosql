import {useState} from 'react'

interface HumanReviewPanelProps {
    disabled: boolean
    onSubmit: (approved: boolean, feedback: string) => void
}

export function HumanReviewPanel({disabled, onSubmit}: HumanReviewPanelProps) {
    const [feedback, setFeedback] = useState('Confirm Execution')
    return (
        <section className="rounded-md border border-amber-300 bg-amber-50 p-4">
            <h2 className="mb-3 text-sm font-semibold text-slate-900">Human verification</h2>
            <textarea
                className="mb-3 h-24 w-full resize-none rounded-md border border-slate-300 bg-white p-3 text-sm outline-none focus:border-blue-500"
                value={feedback}
                onChange={(event) => setFeedback(event.target.value)}
            />

            <div className="flex flex-wrap gap-2">
                <button
                    className="rounded-md bg-emerald-600 px-3 py-2 text-sm font-medium text-white disabled:opacity-60"
                    type="button"
                    disabled={disabled}
                    onClick={() => onSubmit(true, feedback)}
                >
                    Approved and execute
                </button>
                <button
                    className="rounded-md bg-slate-800 px-3 py-2 text-sm font-medium text-white disabled:opacity-60"
                    type="button"
                    disabled={disabled}
                    onClick={() => onSubmit(false, feedback)}
                >
                    Redo the plan based on feedback
                </button>


            </div>

        </section>


    )


}