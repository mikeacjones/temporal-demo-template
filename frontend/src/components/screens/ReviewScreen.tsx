type Props = {
  payload: Record<string, unknown>;
  onConfirm: () => void;
  onBack: () => void;
  error?: string | null;
};

export function ReviewScreen({ payload, onConfirm, onBack, error }: Props) {
  return (
    <div className="flex flex-col h-full p-6 gap-4">
      <h2 className="text-xl font-semibold">Review</h2>
      <p className="text-sm text-gray-400">
        Placeholder review screen. The wizard customizes this for the domain.
      </p>
      <pre className="bg-gray-800 rounded p-3 text-sm text-gray-200 overflow-auto">
{JSON.stringify(payload, null, 2)}
      </pre>
      <div className="flex flex-col gap-2 mt-auto">
        {error ? (
          <p className="text-red-400 text-sm">{error}</p>
        ) : null}
        <div className="flex gap-2">
          <button
            onClick={onBack}
            className="border border-gray-600 rounded px-4 py-2 text-white flex-1"
          >
            Back
          </button>
          <button
            onClick={onConfirm}
            className="bg-[var(--accent)] hover:opacity-90 rounded px-4 py-2 text-white font-medium flex-1"
          >
            Confirm
          </button>
        </div>
      </div>
    </div>
  );
}
