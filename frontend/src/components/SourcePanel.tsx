import { useState } from "react";
import type { RetrievedChunk } from "../utils/types";

interface SourcePanelProps {
  chunks: RetrievedChunk[];
  sources: string[];
}

export function SourcePanel({ chunks, sources }: SourcePanelProps) {
  const [open, setOpen] = useState(false);
  const byDoc = groupByDoc(chunks);

  return (
    <div className="rounded-2xl bg-slate-900/70 border border-slate-700/70 px-3 py-2 text-xs text-slate-300">
      <button
        className="flex w-full items-center justify-between"
        type="button"
        onClick={() => setOpen((v) => !v)}
      >
        <span className="font-semibold">
          Sources ({sources.length || Object.keys(byDoc).length})
        </span>
        <span className="text-slate-400">{open ? "Hide" : "Show"}</span>
      </button>
      {open && (
        <div className="mt-2 space-y-2 max-h-60 overflow-y-auto scrollbar-thin pr-1">
          {Object.entries(byDoc).map(([doc, docs]) => (
            <div key={doc} className="rounded-xl bg-slate-950/70 p-2">
              <div className="mb-1 text-[11px] font-semibold text-slate-200">
                {doc}
              </div>
              {docs.map((d, i) => (
                <div
                  key={`${doc}-${i}`}
                  className="mb-1 rounded-lg bg-slate-900/70 p-2 border border-slate-800/80"
                >
                  <div className="mb-1 text-[11px] text-slate-400">
                    Score: {d.score.toFixed(3)}{" "}
                    {d.retrieval_type && `• ${d.retrieval_type}`}
                  </div>
                  <p className="text-[12px] leading-snug text-slate-100">
                    {d.text}
                  </p>
                </div>
              ))}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function groupByDoc(
  chunks: RetrievedChunk[],
): Record<string, RetrievedChunk[]> {
  const groups: Record<string, RetrievedChunk[]> = {};
  for (const c of chunks) {
    const meta = c.metadata || {};
    const doc =
      (meta.doc_name as string | undefined) ||
      (meta.title as string | undefined) ||
      "Unknown document";
    if (!groups[doc]) groups[doc] = [];
    groups[doc].push(c);
  }
  return groups;
}

