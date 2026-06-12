export type User = {
  id: number;
  email: string;
  name: string;
  role: "user" | "admin";
  profile_image: string;
  interests: string[];
};

export type Quiz = {
  id: number;
  title: string;
  description: string;
  category: string;
  difficulty: string;
  question_type: string;
  status: string;
  is_ai_generated: boolean;
  tags: string[];
  times_taken: number;
  average_score: number;
  author: User;
  questions: {
    id: number;
    prompt: string;
    correct_answer: string;
    explanation: string;
    options: { id: number; text: string; is_correct: boolean }[];
  }[];
};

export type AdminReport = {
  id: number;
  quiz_id: number;
  quiz_title: string;
  reporter_email: string;
  reason: string;
  status: string;
  created_at: string;
};

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export function getToken() {
  return localStorage.getItem("token") ?? "";
}

export function setToken(token: string) {
  localStorage.setItem("token", token);
}

export function clearToken() {
  localStorage.removeItem("token");
}

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  const headers = new Headers(options.headers);
  if (!(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }
  const token = getToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(body.detail ?? "Request failed");
  }
  return response.json();
}
