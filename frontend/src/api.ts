import type {
  GenerateRequest,
  GenerateResponse,
  Party,
  TemplateInfo,
} from "./types";

async function json<T>(resp: Response): Promise<T> {
  if (!resp.ok) {
    let detail = `Ошибка ${resp.status}`;
    try {
      const body = await resp.json();
      if (body?.detail) detail = typeof body.detail === "string" ? body.detail : detail;
    } catch {
      /* тело не JSON — оставляем общий текст */
    }
    throw new Error(detail);
  }
  return resp.json() as Promise<T>;
}

export function fetchTemplates(): Promise<TemplateInfo[]> {
  return fetch("/api/templates").then((r) => json<TemplateInfo[]>(r));
}

export function fetchDefaultSeller(): Promise<Party> {
  return fetch("/api/default-seller").then((r) => json<Party>(r));
}

export function generate(request: GenerateRequest): Promise<GenerateResponse> {
  return fetch("/api/generate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(request),
  }).then((r) => json<GenerateResponse>(r));
}
