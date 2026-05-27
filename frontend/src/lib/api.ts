import type { DocumentType, FormDocument, Language, ValidationResult } from "@/lib/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (!(init.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  const response = await fetch(`${API_URL}${path}`, { ...init, headers });
  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: response.statusText }));
    throw new Error(typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail));
  }
  return response.json() as Promise<T>;
}

export const api = {
  uploadForm(file: File, language: Language, documentType: DocumentType) {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("language", language);
    formData.append("document_type", documentType);
    return request<FormDocument>("/api/forms/upload", { method: "POST", body: formData });
  },
  getForm(formId: string) {
    return request<FormDocument>(`/api/forms/${formId}`);
  },
  explain(formId: string, fieldId: string, language: Language) {
    return request<{ field_id: string; explanation: string }>(`/api/forms/${formId}/explain`, {
      method: "POST",
      body: JSON.stringify({ field_id: fieldId, language }),
    });
  },
  validate(formId: string, answers: Record<string, string>) {
    return request<ValidationResult>(`/api/forms/${formId}/validate`, {
      method: "POST",
      body: JSON.stringify({ answers }),
    });
  },
  autofill(formId: string, answers: Record<string, string>, activeFieldId?: string) {
    return request<{ answers: Record<string, string>; changed_fields: string[] }>(`/api/forms/${formId}/autofill`, {
      method: "POST",
      body: JSON.stringify({ answers, active_field_id: activeFieldId }),
    });
  },
  assistant(formId: string, message: string, language: Language, answers: Record<string, string>) {
    return request<{ message: string; suggested_answers: Record<string, string> }>(`/api/forms/${formId}/assistant`, {
      method: "POST",
      body: JSON.stringify({ message, language, answers }),
    });
  },
  voice(formId: string, audio: Blob, language: Language) {
    const formData = new FormData();
    formData.append("audio", audio, "voice.webm");
    formData.append("language", language);
    return request<{ transcript: string; answers: Record<string, string> }>(`/api/forms/${formId}/voice`, {
      method: "POST",
      body: formData,
    });
  },
  export(formId: string, answers: Record<string, string>) {
    return request<{ export_path: string; download_url: string | null; data: Record<string, unknown> }>(`/api/forms/${formId}/export`, {
      method: "POST",
      body: JSON.stringify({ answers }),
    });
  },
};
