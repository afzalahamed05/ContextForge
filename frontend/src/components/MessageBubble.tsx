import type { Message } from "../utils/types";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

interface MessageBubbleProps {
  message: Message;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message.content);
    } catch {
      // ignore clipboard errors
    }
  };

  return (
    <div
      className={`flex w-full ${
        isUser ? "justify-end" : "justify-start"
      }`}
    >
      <div
        className={`max-w-2xl rounded-2xl px-4 py-3 text-sm shadow-soft transition ${
          isUser
            ? "bg-indigo-600 text-white rounded-br-sm"
            : "bg-slate-900/80 border border-slate-700/80 rounded-bl-sm"
        }`}
      >
        {!isUser && (
          <div className="mb-1 flex items-center justify-between gap-2 text-[11px] text-slate-400">
            <span>ContextForge</span>
            <button
              type="button"
              onClick={handleCopy}
              className="rounded-full border border-slate-600 px-2 py-0.5 hover:bg-slate-800/90"
            >
              Copy
            </button>
          </div>
        )}
        <div className="prose prose-invert max-w-none prose-p:my-1 prose-ul:my-1 prose-li:my-0.5 text-[13px]">
          <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {message.content}
          </ReactMarkdown>
        </div>
        {message.error && (
          <div className="mt-2 text-xs text-rose-400">{message.error}</div>
        )}
      </div>
    </div>
  );
}

