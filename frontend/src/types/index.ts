export type StepStatus = 'pending' | 'running' | 'completed' | 'failed' | 'retrying'

export type PresentationMode = 'simple' | 'detailed'

export type WorkflowEvent = {
  step: string
  status: StepStatus
  attempt: number
  max_attempts: number
  error?: string | null
  detail?: string
  timestamp: string
}

export type Step = {
  key: string
  label: string
  service: string
  icon: string
  conditionalScenario?: string
  isCompensation?: boolean
}

export type Settings = {
  scenario: string
  presentation_mode: PresentationMode
}
