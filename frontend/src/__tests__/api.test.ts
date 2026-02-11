import { describe, expect, it, vi } from "vitest";
import axios from "axios";
import { sendQuery, checkHealth } from "../services/api";

vi.mock("axios");
const mockedAxios = axios as unknown as {
  get: ReturnType<typeof vi.fn>;
  post: ReturnType<typeof vi.fn>;
};

describe("API service", () => {
  it("checkHealth returns true when backend is ok", async () => {
    mockedAxios.get = vi.fn().mockResolvedValue({
      status: 200,
      data: { status: "ok" },
    });

    await expect(checkHealth()).resolves.toBe(true);
  });

  it("sendQuery returns response body", async () => {
    mockedAxios.post = vi.fn().mockResolvedValue({
      data: { answer: "hello", sources: [], results: [] },
    });

    const res = await sendQuery("hi");
    expect(res.answer).toBe("hello");
  });
});

