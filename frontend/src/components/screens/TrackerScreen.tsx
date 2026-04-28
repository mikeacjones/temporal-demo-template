import type { WorkflowEvent } from "../../types";

type Props = {
  workflowId: string;
  events: WorkflowEvent[];
  finalStatus: string | null;
  onDone: () => void;
};

export function TrackerScreen({ workflowId, events, finalStatus, onDone }: Props) {

  return (
    <div className="flex flex-col h-full p-6 gap-4">
      <h2 className="text-xl font-semibold">Tracking</h2>
      <p className="text-xs text-gray-500">Workflow: {workflowId}</p>
      <ul className="flex-1 overflow-auto text-sm space-y-1">
        {events.map((e, i) => (
          <li key={i} className="text-gray-300">
            <span className="font-mono text-xs text-gray-500">{e.timestamp}</span>{" "}
            <span className="font-medium">{e.step}</span> — {e.status}
            {e.error ? <span className="text-red-400"> ({e.error})</span> : null}
          </li>
        ))}
      </ul>
      {finalStatus ? (
        <button
          onClick={onDone}
          className="bg-[var(--accent)] hover:opacity-90 rounded px-4 py-2 text-white font-medium mt-auto"
        >
          Done
        </button>
      ) : null}
    </div>
  );
}
