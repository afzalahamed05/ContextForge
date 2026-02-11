import { render, screen } from "@testing-library/react";
import { ChatWindow } from "../components/ChatWindow";
import type { ChatSession } from "../utils/types";

const noop = async () => {};

test("renders empty state when no session", () => {
  render(
    <ChatWindow
      session={null}
      isSending={false}
      onSend={noop}
      onRegenerate={noop}
    />,
  );

  expect(
    screen.getByText(/ask anything about your documents/i),
  ).toBeInTheDocument();
});

test("renders messages when session has messages", () => {
  const session: ChatSession = {
    id: "1",
    title: "Test",
    createdAt: Date.now(),
    updatedAt: Date.now(),
    messages: [
      { id: "m1", role: "user", content: "Hi", createdAt: Date.now() },
      {
        id: "m2",
        role: "assistant",
        content: "Hello",
        createdAt: Date.now(),
      },
    ],
  };

  render(
    <ChatWindow
      session={session}
      isSending={false}
      onSend={noop}
      onRegenerate={noop}
    />,
  );

  expect(screen.getByText("Hi")).toBeInTheDocument();
  expect(screen.getByText("Hello")).toBeInTheDocument();
});

