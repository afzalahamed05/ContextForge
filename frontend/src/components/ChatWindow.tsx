import type { ChatSession } from "../utils/types";
import { MessageBubble } from "./MessageBubble";
import { InputBar } from "./InputBar";
import { TypingIndicator } from "./TypingIndicator";
import { SourcePanel } from "./SourcePanel";
import { useEffect, useRef } from "react";

interface ChatWindowProps {
  session: ChatSession | null;
  isSending: boolean;
  onSend: (content: string) => Promise<void>;
  onRegenerate: () => Promise<void>;
}

export function ChatWindow({
  session,
  isSending,
  onSend,
  onRegenerate,
}: ChatWindowProps) {
  const scrollRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const el = scrollRef.current;
    if (!el) return;
    el.scrollTop = el.scrollHeight;
  }, [session?.messages.length, isSending]);

  const lastAssistant = session?.messages
    ?.slice()
    .reverse()
    .find((m) => m.role === "assistant");

  return (
    <div className="flex flex-col h-full">
      <div
        ref={scrollRef}
        className="flex-1 overflow-y-auto px-4 pt-4 pb-2 space-y-4 scrollbar-thin"
      >
        {!session || session.messages.length === 0 ? (
          <div className="mt-10 text-center text-sm text-slate-400">
            Ask anything about your documents.
          </div>
        ) : (
          session.messages.map((m) => (
            <div key={m.id}>
              <MessageBubble message={m} />
              {m.role === "assistant" && m.chunks && m.chunks.length > 0 && (
                <div className="mt-2 ml-10 max-w-2xl">
                  <SourcePanel chunks={m.chunks} sources={m.sources ?? []} />
                </div>
              )}
            </div>
          ))
        )}
        {isSending && (
          <div className="ml-10 mt-2">
            <TypingIndicator />
          </div>
        )}
      </div>

      <div className="border-t border-slate-800/70 px-4 py-3">
        <InputBar
          disabled={isSending}
          onSend={onSend}
          onRegenerate={onRegenerate}
          canRegenerate={!!lastAssistant}
        />
      </div>
    </div>
  );
}

