import { Sidebar } from "./components/Sidebar";
import { ChatWindow } from "./components/ChatWindow";
import { useChat } from "./hooks/useChat";
import { useTheme } from "./hooks/useTheme";
import { ThemeToggle } from "./components/ThemeToggle";

export default function App() {
  const {
    sessions,
    activeSession,
    isSending,
    backendHealthy,
    createNewSession,
    selectSession,
    sendMessage,
    regenerateLast,
  } = useChat();
  const { theme, toggleTheme } = useTheme();

  return (
    <div className="min-h-screen flex bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 text-slate-100">
      <aside className="w-72 hidden md:flex flex-col border-r border-slate-800/60 p-4 glass-panel m-4 mr-0">
        <div className="flex items-center justify-between mb-4">
          <h1 className="text-lg font-semibold tracking-tight">ContextForge</h1>
          <ThemeToggle theme={theme} toggle={toggleTheme} />
        </div>
        <Sidebar
          sessions={sessions}
          activeSessionId={activeSession?.id ?? null}
          onNewChat={createNewSession}
          onSelectSession={selectSession}
          backendHealthy={backendHealthy}
        />
      </aside>

      <main className="flex-1 flex flex-col p-4 md:p-6">
        <div className="flex md:hidden justify-between items-center mb-4">
          <h1 className="text-lg font-semibold tracking-tight">ContextForge</h1>
          <ThemeToggle theme={theme} toggle={toggleTheme} />
        </div>
        <div className="flex-1 glass-panel flex flex-col overflow-hidden">
          <ChatWindow
            session={activeSession}
            isSending={isSending}
            onSend={sendMessage}
            onRegenerate={regenerateLast}
          />
        </div>
      </main>
    </div>
  );
}

