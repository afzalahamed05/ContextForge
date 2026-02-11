import type { ChatSession } from "../utils/types";
import { motion } from "framer-motion";

interface SidebarProps {
  sessions: ChatSession[];
  activeSessionId: string | null;
  onNewChat: () => void;
  onSelectSession: (id: string) => void;
  backendHealthy: boolean | null;
}

export function Sidebar({
  sessions,
  activeSessionId,
  onNewChat,
  onSelectSession,
  backendHealthy,
}: SidebarProps) {
  return (
    <div className="flex flex-col h-full">
      <button
        onClick={onNewChat}
        type="button"
        className="mb-4 inline-flex items-center justify-center rounded-2xl bg-accent px-3 py-2 text-sm font-medium shadow-soft transition hover:bg-indigo-500"
      >
        + New chat
      </button>

      <div className="mb-4 text-xs text-slate-400 flex items-center justify-between">
        <div>
          <span className="font-semibold">Backend:</span>{" "}
          {backendHealthy === null && "Checking..."}
          {backendHealthy === true && (
            <span className="text-emerald-400">Healthy</span>
          )}
          {backendHealthy === false && (
            <span className="text-rose-400">Unavailable</span>
          )}
        </div>
      </div>

      <div className="flex-1 overflow-y-auto space-y-1 pr-1 scrollbar-thin">
        {sessions.map((s) => (
          <motion.button
            key={s.id}
            initial={{ opacity: 0, y: 4 }}
            animate={{ opacity: 1, y: 0 }}
            type="button"
            className={`w-full text-left px-3 py-2 rounded-2xl text-sm transition border border-transparent ${
              s.id === activeSessionId
                ? "bg-slate-800/80 border-slate-700"
                : "bg-slate-900/40 hover:bg-slate-800/70"
            }`}
            onClick={() => onSelectSession(s.id)}
          >
            <div className="truncate font-medium">
              {s.title || "Untitled chat"}
            </div>
            <div className="text-[11px] text-slate-400">
              {s.messages.length} messages
            </div>
          </motion.button>
        ))}
        {sessions.length === 0 && (
          <p className="text-xs text-slate-500 mt-2">
            No chats yet. Start a new conversation.
          </p>
        )}
      </div>
    </div>
  );
}

