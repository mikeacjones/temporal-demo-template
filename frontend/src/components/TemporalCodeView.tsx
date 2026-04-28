import { type ReactNode, useMemo } from 'react'
import { workflowCode } from '../data/workflowCode'
import type { StepStatus, WorkflowEvent } from '../types'

interface TemporalCodeViewProps {
  events: WorkflowEvent[]
  finalStatus: string | null
}

function getActiveSteps(events: WorkflowEvent[]): Record<string, StepStatus> {
  const result: Record<string, StepStatus> = {}
  for (const event of events) {
    result[event.step] = event.status
  }
  return result
}

/** Returns the highlight class for a 1-based line number given the current step statuses */
function getLineHighlight(
  lineNumber: number,
  activeSteps: Record<string, StepStatus>,
  highlights: Record<string, [number, number]>,
): string {
  for (const [stepKey, [start, end]] of Object.entries(highlights)) {
    if (lineNumber >= start && lineNumber <= end) {
      const status = activeSteps[stepKey]
      if (status) return STEP_BG[status] || ''
    }
  }
  return ''
}

const STEP_BG: Record<string, string> = {
  running: 'bg-blue-500/15 border-l-2 border-blue-400',
  completed: 'bg-green-500/8',
  retrying: 'bg-yellow-500/15 border-l-2 border-yellow-400',
  failed: 'bg-red-500/15 border-l-2 border-red-400',
}

const KEYWORDS = new Set([
  'class', 'async', 'def', 'await', 'for', 'in', 'try', 'except',
  'if', 'return', 'lambda', 'True', 'False', 'None', 'self',
])

const BUILTINS = new Set([
  'workflow', 'activity', 'RetryPolicy', 'timedelta',
])

const METHODS = new Set([
  'execute_activity', 'wait_condition', 'defn', 'run', 'signal', 'query', 'append',
])

function tokenizeLine(text: string): ReactNode[] {
  if (!text.trim()) return [text]

  const parts: ReactNode[] = []
  let i = 0
  let key = 0

  while (i < text.length) {
    // Comments
    if (text[i] === '#') {
      parts.push(
        <span key={key++} className="text-gray-500 italic">
          {text.slice(i)}
        </span>
      )
      return parts
    }

    // Strings
    if (text[i] === '"' || text[i] === "'") {
      const quote = text[i]
      let end = i + 1
      while (end < text.length && text[end] !== quote) end++
      end++ // include closing quote
      parts.push(
        <span key={key++} className="text-green-400">
          {text.slice(i, end)}
        </span>
      )
      i = end
      continue
    }

    // Decorators
    if (text[i] === '@') {
      let end = i + 1
      while (end < text.length && /[\w.]/.test(text[end])) end++
      parts.push(
        <span key={key++} className="text-yellow-400">
          {text.slice(i, end)}
        </span>
      )
      i = end
      continue
    }

    // Numbers
    if (/\d/.test(text[i]) && (i === 0 || !/\w/.test(text[i - 1]))) {
      let end = i
      while (end < text.length && /[\d.]/.test(text[end])) end++
      parts.push(
        <span key={key++} className="text-orange-300">
          {text.slice(i, end)}
        </span>
      )
      i = end
      continue
    }

    // Words (identifiers/keywords)
    if (/[a-zA-Z_]/.test(text[i])) {
      let end = i
      while (end < text.length && /[\w]/.test(text[end])) end++
      const word = text.slice(i, end)

      if (KEYWORDS.has(word)) {
        parts.push(
          <span key={key++} className={word === 'self' || word === 'True' || word === 'False' || word === 'None' ? 'text-orange-400' : 'text-purple-400'}>
            {word}
          </span>
        )
      } else if (BUILTINS.has(word)) {
        parts.push(
          <span key={key++} className="text-blue-400">
            {word}
          </span>
        )
      } else if (METHODS.has(word)) {
        parts.push(
          <span key={key++} className="text-yellow-300">
            {word}
          </span>
        )
      } else {
        parts.push(<span key={key++}>{word}</span>)
      }
      i = end
      continue
    }

    // Operators and punctuation
    if ('=()[]{}:,.+-*/<>!'.includes(text[i])) {
      parts.push(
        <span key={key++} className="text-gray-400">
          {text[i]}
        </span>
      )
      i++
      continue
    }

    // Default: whitespace and other
    parts.push(<span key={key++}>{text[i]}</span>)
    i++
  }

  return parts
}

export function TemporalCodeView({ events, finalStatus: _finalStatus }: TemporalCodeViewProps) {
  const lines = useMemo(() => workflowCode.source.split('\n'), [])

  const activeSteps = useMemo(() => getActiveSteps(events), [events])

  return (
    <div className="h-full flex flex-col bg-[#1a1b26]">
      {/* Header */}
      <div className="px-4 py-3 border-b border-gray-700 flex items-center justify-between">
        <div>
          <h2 className="text-sm font-bold text-gray-200 uppercase tracking-wider">
            Workflow Code
          </h2>
          <p className="text-xs text-gray-500 mt-0.5">{workflowCode.language}</p>
        </div>
      </div>

      {/* Code */}
      <div className="flex-1 overflow-y-auto p-3 font-mono text-[13px] leading-5">
        {lines.map((line, i) => {
          const lineNumber = i + 1
          const bgClass = getLineHighlight(lineNumber, activeSteps, workflowCode.highlights)
          const isBlank = !line.trim()

          return (
            <div
              key={i}
              className={`flex min-h-[20px] transition-colors duration-300 ${bgClass}`}
            >
              <span className="w-8 flex-shrink-0 text-right pr-2 text-gray-600 select-none text-xs leading-5">
                {lineNumber}
              </span>
              <span className={`flex-1 ${isBlank ? '' : 'whitespace-pre'} text-gray-300`}>
                {isBlank ? ' ' : tokenizeLine(line)}
              </span>
            </div>
          )
        })}

        {/* Footer message */}
        <div className="mt-6 px-3 py-3 border-t border-gray-700/50">
          {events.length === 0 ? (
            <p className="text-xs text-gray-600 italic">
              Initiate a workflow to see the code light up as each activity runs
            </p>
          ) : (
            <div className="text-xs text-gray-500 space-y-1">
              <p>No message queues. No retry services. No dead letter queues.</p>
              <p className="text-gray-400 font-medium">
                Retries, signals, and compensation — all built in to Temporal.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
