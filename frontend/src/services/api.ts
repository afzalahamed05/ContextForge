import axios from "axios";
import type { QueryResponse } from "../utils/types";

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "/api",
  // Match or exceed backend QUERY_TIMEOUT_SECONDS (can be high on cold start
  // while models download). Default 600s for initial warm-up, override via
  // VITE_API_TIMEOUT_MS if needed.
  timeout: Number(import.meta.env.VITE_API_TIMEOUT_MS ?? "600000"),
});

async function withRetry<T>(fn: () => Promise<T>, retries = 2): Promise<T> {
  let lastError: unknown;

  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      return await fn();
    } catch (err) {
      lastError = err;
      if (attempt === retries) break;
      await new Promise((resolve) =>
        setTimeout(resolve, 300 * (attempt + 1)),
      );
    }
  }

  throw lastError;
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await apiClient.get("/health");
    return res.status === 200 && res.data?.status === "ok";
  } catch {
    return false;
  }
}

export async function sendQuery(
  query: string,
  topK = 5,
): Promise<QueryResponse> {
  return withRetry(async () => {
    const res = await apiClient.post<QueryResponse>("/query", {
      q: query,
      top_k: topK,
    });
    return res.data;
  });
}

