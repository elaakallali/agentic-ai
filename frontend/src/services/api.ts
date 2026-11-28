import type { ChatRequest, ChatResponse, LotResult } from "../types/api";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });

  if (!response.ok) {
    throw new Error(`API request failed with status ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export function searchLots(query: URLSearchParams): Promise<LotResult[]> {
  return request(`/lots?${query.toString()}`);
}

export function sendChat(payload: ChatRequest): Promise<ChatResponse> {
  return request("/chat", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

