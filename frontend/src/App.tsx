import { useState } from "react";
import { PhoneFrame } from "./components/PhoneFrame";
import { BackstagePanel } from "./components/BackstagePanel";
import { TemporalCodeView } from "./components/TemporalCodeView";
import { SettingsModal } from "./components/SettingsModal";
import { StartScreen } from "./components/screens/StartScreen";
import { ReviewScreen } from "./components/screens/ReviewScreen";
import { TrackerScreen } from "./components/screens/TrackerScreen";
import { useSSE } from "./hooks/useSSE";
import type { Settings } from "./types";

type Screen = "start" | "review" | "tracker";

export default function App() {
  const [screen, setScreen] = useState<Screen>("start");
  const [payload, setPayload] = useState<Record<string, unknown>>({});
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [settings, setSettings] = useState<Settings>({
    scenario: "happy-path",
    presentation_mode: "simple",
  });

  const [startError, setStartError] = useState<string | null>(null);

  const { events, finalStatus, reset } = useSSE(workflowId);

  async function startWorkflow() {
    setStartError(null);
    try {
      const resp = await fetch("/api/workflows", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ payload, scenario: settings.scenario }),
      });
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      if (!data.workflow_id) throw new Error("Missing workflow_id in response");
      setWorkflowId(data.workflow_id);
      setScreen("tracker");
    } catch (err) {
      setStartError(err instanceof Error ? err.message : "Failed to start workflow");
    }
  }

  function handleDone() {
    reset();
    setScreen("start");
    setWorkflowId(null);
    setPayload({});
  }

  return (
    <div className="flex h-screen bg-gray-950 text-gray-100">
      <header className="absolute top-0 right-0 p-4 z-10">
        <button
          onClick={() => setSettingsOpen(true)}
          aria-label="Settings"
          className="text-gray-400 hover:text-white transition-colors text-xl"
        >
          ⚙️
        </button>
      </header>

      {/* Left column: phone */}
      <section className="flex-1 flex items-center justify-center">
        <PhoneFrame>
          {screen === "start" && (
            <StartScreen
              onNext={(p) => {
                setPayload(p);
                setScreen("review");
              }}
            />
          )}
          {screen === "review" && (
            <ReviewScreen
              payload={payload}
              onBack={() => {
                setStartError(null);
                setScreen("start");
              }}
              onConfirm={startWorkflow}
              error={startError}
            />
          )}
          {screen === "tracker" && workflowId && (
            <TrackerScreen
              workflowId={workflowId}
              events={events}
              finalStatus={finalStatus}
              onDone={handleDone}
            />
          )}
        </PhoneFrame>
      </section>

      {/* Middle column: backstage panel (includes WorkflowDiagram internally) */}
      <section className="w-[400px] border-l border-gray-800 flex flex-col">
        <BackstagePanel
          events={events}
          settings={settings}
          finalStatus={finalStatus}
        />
      </section>

      {/* Right column: workflow code view */}
      <section className="w-[480px] border-l border-gray-800">
        <TemporalCodeView events={events} finalStatus={finalStatus} />
      </section>

      <SettingsModal
        open={settingsOpen}
        settings={settings}
        onSave={(s) => {
          setSettings(s);
          setSettingsOpen(false);
        }}
        onClose={() => setSettingsOpen(false)}
      />
    </div>
  );
}
