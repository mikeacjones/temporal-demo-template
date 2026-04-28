import { useEffect, useRef, useState } from 'react'
import type { WorkflowEvent } from '../types'

export function useSSE(workflowId: string | null) {
  const [events, setEvents] = useState<WorkflowEvent[]>([])
  const [finalStatus, setFinalStatus] = useState<string | null>(null)
  const sourceRef = useRef<EventSource | null>(null)

  useEffect(() => {
    if (!workflowId) {
      setEvents([])
      setFinalStatus(null)
      return
    }

    const source = new EventSource(`/api/workflows/${workflowId}/events`)
    sourceRef.current = source

    source.addEventListener('workflow_update', (e) => {
      const event: WorkflowEvent = JSON.parse((e as MessageEvent).data)
      setEvents((prev) => [...prev, event])
    })

    source.addEventListener('workflow_complete', (e) => {
      const data = JSON.parse((e as MessageEvent).data)
      setFinalStatus(data.final_status)
      source.close()
    })

    source.addEventListener('timeout', () => {
      source.close()
    })

    source.onerror = () => {
      source.close()
    }

    return () => {
      source.close()
      sourceRef.current = null
    }
  }, [workflowId])

  const reset = () => {
    sourceRef.current?.close()
    setEvents([])
    setFinalStatus(null)
  }

  return { events, finalStatus, reset }
}
