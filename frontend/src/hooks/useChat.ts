import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { v4 as uuid } from "uuid";
import { sendQuery, checkHealth } from "../services/api";
import { loadSessions, saveSessions } from "../utils/storage";
import type { ChatSession, Message } from "../utils/types";

interface UseChatResult {
  sessions: ChatSession[];
  activeSession: ChatSession | null;
  isSending: boolean;
  backendHealthy: boolean | null;
  createNewSession: () => void;
  selectSession: (id: string) => void;
  sendMessage: (content: string) => Promise<void>;
  regenerateLast: () => Promise<void>;
}

export function useChat(): UseChatResult {
  const [sessions, setSessions] = useState<ChatSession[]>(() =>
    loadSessions(),
  );
  const [activeId, setActiveId] = useState<string | null>(
    () => sessions[0]?.id ?? null,
  );
  const [isSending, setIsSending] = useState(false);
  const [backendHealthy, setBackendHealthy] = useState<boolean | null>(null);

  const scrollPositions = useRef<Map<string, number>>(new Map());

  useEffect(() => {
    checkHealth().then(setBackendHealthy);
  }, []);

  useEffect(() => {
    saveSessions(sessions);
  }, [sessions]);

  const activeSession = useMemo(
    () => sessions.find((s) => s.id === activeId) ?? sessions[0] ?? null,
    [sessions, activeId],
  );

  const createNewSession = useCallback(() => {
    const now = Date.now();
    const newSession: ChatSession = {
      id: uuid(),
      title: "New chat",
      createdAt: now,
      updatedAt: now,
      messages: [],
    };
    setSessions((prev) => [newSession, ...prev]);
    setActiveId(newSession.id);
  }, []);

  const selectSession = useCallback((id: string) => {
    // store scroll position if needed using scrollPositions.current
    setActiveId(id);
  }, []);

  const updateSession = useCallback(
    (id: string, updater: (s: ChatSession) => ChatSession) => {
      setSessions((prev) => prev.map((s) => (s.id === id ? updater(s) : s)));
    },
    [],
  );

  const pushMessage = useCallback(
    (role: Message["role"], content: string, extras?: Partial<Message>) => {
      if (!activeSession) return;
      const sessionId = activeSession.id;
      const msg: Message = {
        id: uuid(),
        role,
        content,
        createdAt: Date.now(),
        ...extras,
      };
      updateSession(sessionId, (s) => ({
        ...s,
        title:
          s.messages.length === 0 && role === "user"
            ? content.slice(0, 60)
            : s.title,
        messages: [...s.messages, msg],
        updatedAt: Date.now(),
      }));
    },
    [activeSession, updateSession],
  );

  const sendMessage = useCallback(
    async (content: string) => {
      if (!content.trim() || !activeSession) return;
      setIsSending(true);
      const sessionId = activeSession.id;
      pushMessage("user", content.trim());

      try {
        const res = await sendQuery(content.trim());
        // Use sessionId captured here so we don't depend on activeSession changing
        const assistantMsg: Message = {
          id: uuid(),
          role: "assistant",
          content: res.answer,
          createdAt: Date.now(),
          sources: res.sources,
          chunks: res.results,
        };
        updateSession(sessionId, (s) => ({
          ...s,
          messages: [...s.messages, assistantMsg],
          updatedAt: Date.now(),
        }));
      } catch (err: any) {
        pushMessage("assistant", "Something went wrong while contacting the backend.", {
          error: err?.message ?? "Unknown error",
        });
      } finally {
        setIsSending(false);
      }
    },
    [activeSession, pushMessage, updateSession],
  );

  const regenerateLast = useCallback(async () => {
    if (!activeSession) return;
    const msgs = activeSession.messages;
    const lastUser = [...msgs].reverse().find((m) => m.role === "user");
    if (!lastUser) return;
    await sendMessage(lastUser.content);
  }, [activeSession, sendMessage]);

  return {
    sessions,
    activeSession,
    isSending,
    backendHealthy,
    createNewSession,
    selectSession,
    sendMessage,
    regenerateLast,
  };
}

