import type { Settings } from '../types'

interface Scenario {
  value: string
  label: string
  description: string
}

const defaultScenarios: Scenario[] = [
  {
    value: 'happy-path',
    label: 'Happy path',
    description: 'Workflow runs end-to-end without failures.',
  },
  {
    value: 'transient-failure',
    label: 'Transient failure',
    description: "Activity retries demonstrate Temporal's automatic recovery.",
  },
  {
    value: 'business-rejection',
    label: 'Business rejection',
    description: 'Saga compensation reverses partial work.',
  },
]

interface SettingsModalProps {
  open: boolean
  onClose: () => void
  settings: Settings
  onSave: (s: Settings) => void
  scenarios?: Scenario[]
}

export function SettingsModal({
  open,
  onClose,
  settings,
  onSave,
  scenarios = defaultScenarios,
}: SettingsModalProps) {
  if (!open) return null

  const handleSelectScenario = (scenario: string) => {
    onSave({ ...settings, scenario })
    onClose()
  }

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50">
      <div className="bg-gray-800 rounded-xl p-6 w-[450px] max-h-[80vh] overflow-y-auto border border-gray-700">
        <div className="flex justify-between items-center mb-5">
          <h2 className="text-lg font-bold text-white">Demo Settings</h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-white text-xl transition-colors"
          >
            {'\u{2715}'}
          </button>
        </div>

        <p className="text-xs text-gray-400 uppercase font-bold tracking-wider mb-3">
          Scenario
        </p>

        <div className="space-y-2">
          {scenarios.map((s) => {
            const isActive = settings.scenario === s.value
            return (
              <button
                key={s.value}
                onClick={() => handleSelectScenario(s.value)}
                className={`w-full text-left px-4 py-3 rounded-lg border-2 transition-all ${
                  isActive
                    ? 'border-blue-400 bg-blue-500/20 ring-2 ring-blue-500/30'
                    : 'border-gray-600 bg-gray-700/50 opacity-60 hover:opacity-90'
                }`}
              >
                <div className="flex items-center gap-2">
                  {isActive && (
                    <span className="w-2 h-2 rounded-full bg-white flex-shrink-0" />
                  )}
                  <div>
                    <p className="text-sm font-semibold text-gray-200">{s.label}</p>
                    <p className="text-xs text-gray-400 mt-0.5">{s.description}</p>
                  </div>
                </div>
              </button>
            )
          })}
        </div>

        <div className="mt-5 pt-4 border-t border-gray-700">
          <p className="text-xs text-gray-400 uppercase font-bold tracking-wider mb-3">
            Presentation
          </p>
          <div className="flex gap-2">
            {(['simple', 'detailed'] as const).map((mode) => (
              <button
                key={mode}
                onClick={() => onSave({ ...settings, presentation_mode: mode })}
                className={`flex-1 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  settings.presentation_mode === mode
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-700 text-gray-400 hover:text-gray-200'
                }`}
              >
                {mode === 'simple' ? 'Simple' : 'Detailed'}
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
