"use client";

import { useCallback, useMemo, useState } from "react";

import { api } from "@/lib/api";
import type { ChatMessage, DocumentType, FormDocument, Language, ValidationIssue, ValidationResult } from "@/lib/types";

type Stage = "idle" | "uploading" | "ocr" | "detecting" | "ready" | "validating" | "exporting";

export function useBankFormAssistant() {
  const [language, setLanguage] = useState<Language>("en");
  const [documentType, setDocumentType] = useState<DocumentType>("bank_form");
  const [stage, setStage] = useState<Stage>("idle");
  const [document, setDocument] = useState<FormDocument | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [activeFieldId, setActiveFieldId] = useState<string | null>(null);
  const [issues, setIssues] = useState<ValidationIssue[]>([]);
  const [messages, setMessages] = useState<ChatMessage[]>([
    { id: "welcome", role: "assistant", content: "Upload a bank form or medical document. Everything runs locally with Ollama, OCR, and local Whisper." },
  ]);
  const [error, setError] = useState<string | null>(null);
  const [exportUrl, setExportUrl] = useState<string | null>(null);

  const progress = useMemo(() => {
    const scores: Record<Stage, number> = { idle: 0, uploading: 18, ocr: 42, detecting: 68, ready: 100, validating: 82, exporting: 92 };
    return scores[stage];
  }, [stage]);

  const upload = useCallback(
    async (file: File) => {
      setError(null);
      setExportUrl(null);
      setStage("uploading");
      try {
        setStage("ocr");
        const uploaded = await api.uploadForm(file, language, documentType);
        setStage("detecting");
        setDocument(uploaded);
        setAnswers(uploaded.answers ?? {});
        setStage("ready");
      } catch (cause) {
        setStage("idle");
        setError(cause instanceof Error ? cause.message : "Upload failed");
      }
    },
    [documentType, language],
  );

  const updateAnswer = useCallback((fieldId: string, value: string) => {
    setAnswers((current) => ({ ...current, [fieldId]: value }));
  }, []);

  const explain = useCallback(
    async (fieldId: string) => {
      if (!document) return;
      const response = await api.explain(document.id, fieldId, language);
      setDocument((current) =>
        current
          ? { ...current, fields: current.fields.map((field) => (field.id === fieldId ? { ...field, explanation: response.explanation } : field)) }
          : current,
      );
    },
    [document, language],
  );

  const autofill = useCallback(async () => {
    if (!document) return;
    const response = await api.autofill(document.id, answers, activeFieldId ?? undefined);
    setAnswers(response.answers);
  }, [activeFieldId, answers, document]);

  const validate = useCallback(async (): Promise<ValidationResult | null> => {
    if (!document) return null;
    setStage("validating");
    try {
      const result = await api.validate(document.id, answers);
      setIssues(result.issues);
      setAnswers(result.normalized_answers);
      return result;
    } finally {
      setStage("ready");
    }
  }, [answers, document]);

  const sendAssistantMessage = useCallback(
    async (content: string) => {
      if (!document || !content.trim()) return;
      const userMessage = { id: crypto.randomUUID(), role: "user" as const, content };
      setMessages((current) => [...current, userMessage]);
      const response = await api.assistant(document.id, content, language, answers);
      if (Object.keys(response.suggested_answers).length > 0) {
        setAnswers((current) => ({ ...current, ...response.suggested_answers }));
      }
      setMessages((current) => [...current, { id: crypto.randomUUID(), role: "assistant", content: response.message }]);
    },
    [answers, document, language],
  );

  const submitVoice = useCallback(
    async (audio: Blob) => {
      if (!document) return;
      const response = await api.voice(document.id, audio, language);
      if (response.transcript) {
        setMessages((current) => [...current, { id: crypto.randomUUID(), role: "user", content: response.transcript }]);
      }
      if (Object.keys(response.answers).length > 0) {
        setAnswers((current) => ({ ...current, ...response.answers }));
      }
    },
    [document, language],
  );

  const exportPdf = useCallback(async () => {
    if (!document) return;
    setStage("exporting");
    try {
      const result = await api.export(document.id, answers);
      setExportUrl(result.download_url);
    } finally {
      setStage("ready");
    }
  }, [answers, document]);

  return {
    language,
    setLanguage,
    documentType,
    setDocumentType,
    stage,
    progress,
    document,
    answers,
    activeFieldId,
    setActiveFieldId,
    issues,
    messages,
    error,
    exportUrl,
    upload,
    updateAnswer,
    explain,
    autofill,
    validate,
    sendAssistantMessage,
    submitVoice,
    exportPdf,
  };
}
