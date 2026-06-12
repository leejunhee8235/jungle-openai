import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { renderToString } from "react-dom/server";
import { MemoryRouter } from "react-router-dom";
import { describe, expect, it, vi } from "vitest";
import App from "./App";

vi.stubGlobal("fetch", vi.fn(() => Promise.resolve({ ok: true, json: () => Promise.resolve([]) })));
vi.stubGlobal("localStorage", {
  getItem: () => "",
  setItem: vi.fn(),
  removeItem: vi.fn(),
});

describe("App", () => {
  it("renders the quiz feed entry screen", () => {
    const html = renderToString(
      <QueryClientProvider client={new QueryClient()}>
        <MemoryRouter>
          <App />
        </MemoryRouter>
      </QueryClientProvider>,
    );
    expect(html).toContain("스마트 퀴즈 게시판");
  });
});
