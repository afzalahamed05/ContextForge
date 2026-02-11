import { FormEvent, useState } from "react";
import { Loader } from "./Loader";

interface InputBarProps {
  disabled: boolean;
  onSend: (content: string) => Promise<void>;
  onRegenerate: () => Promise<void>;
  canRegenerate: boolean;
}

export function InputBar({
  disabled,
  onSend,
  onRegenerate,
  canRegenerate,
}: InputBarProps) {
  const [value, setValue] = useState("");

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    const trimmed = value.trim();
    if (!trimmed) return;
    setValue("");
    await onSend(trimmed);
  };

  return (
    <form onSubmit={handleSubmit} className="flex items-end gap-2">
      <textarea
        rows={1}
        value={value}
        onChange={(e) => setValue(e.target.value)}
        placeholder="Ask a question..."
        disabled={disabled}
        className="flex-1 resize-none rounded-2xl bg-slate-900/80 border border-slate-700/70 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500/70 scrollbar-thin"
        onKeyDown={(e) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            void handleSubmit(e);
          }
        }}
      />
      <button
        type="submit"
        disabled={disabled}
        className="inline-flex h-9 w-9 items-center justify-center rounded-full bg-indigo-600 text-white shadow-soft hover:bg-indigo-500 disabled:opacity-60 disabled:cursor-not-allowed"
        title="Send"
      >
        {disabled ? <Loader /> : <span>↩</span>}
      </button>
      <button
        type="button"
        disabled={!canRegenerate || disabled}
        onClick={() => void onRegenerate()}
        className="hidden sm:inline-flex h-9 items-center justify-center rounded-2xl border border-slate-700/70 px-3 text-xs text-slate-300 hover:bg-slate-800/80 disabled:opacity-60 disabled:cursor-not-allowed"
      >
        Regenerate
      </button>
    </form>
  );
}

