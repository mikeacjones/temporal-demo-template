import { useState } from "react";

type Props = {
  onNext: (payload: Record<string, unknown>) => void;
};

export function StartScreen({ onNext }: Props) {
  const [input, setInput] = useState("");

  return (
    <div className="flex flex-col h-full p-6 gap-4">
      <h2 className="text-xl font-semibold">Start</h2>
      <p className="text-sm text-gray-400">
        Placeholder start screen. The wizard replaces this with the domain-specific
        start UI (e.g., transfer form, order menu, claim filing).
      </p>
      <input
        value={input}
        onChange={(e) => setInput(e.target.value)}
        placeholder="Enter something"
        className="border border-gray-600 bg-gray-800 rounded px-3 py-2 text-white"
      />
      <button
        onClick={() => onNext({ input })}
        className="bg-[var(--accent)] hover:opacity-90 rounded px-4 py-2 text-white font-medium mt-auto"
      >
        Next
      </button>
    </div>
  );
}
