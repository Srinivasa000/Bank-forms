"use client";

import { Cpu, HardDrive, ShieldCheck } from "lucide-react";

import { LanguageSelector } from "@/components/assistant/language-selector";
import type { Language } from "@/lib/types";

export function AppShell({
  language,
  onLanguage,
  children,
}: {
  language: Language;
  onLanguage: (language: Language) => void;
  children: React.ReactNode;
}) {
  return (
    <main className="min-h-screen px-4 py-6 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-7xl">
        <header className="mb-6 flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div className="flex items-center gap-4">
            <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-xl border border-teal-500/20 bg-teal-950/30 text-teal-400 shadow-[0_0_20px_rgba(20,184,166,0.15)]">
              <ShieldCheck className="h-7 w-7" />
            </div>
            <div>
              <h1 className="text-2xl font-extrabold tracking-tight text-white sm:text-3xl font-outfit">
                Smart Form-Filling <span className="text-cyber-gradient font-black">GenAI Assistant</span>
              </h1>
              <p className="text-sm text-zinc-400 font-medium">
                Offline OCR, local Ollama intelligence, speech transcription, validation, and layout-mapped filling.
              </p>
            </div>
          </div>
          <div className="flex shrink-0 items-center">
            <LanguageSelector value={language} onChange={onLanguage} />
          </div>
        </header>

        {/* Local Hardware Mode Status Panel */}
        <div className="glass rounded-xl p-4 border border-teal-500/10 shadow-[0_0_30px_rgba(5,7,15,0.8)] flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-emerald-950/50 border border-emerald-500/20 text-emerald-400">
              <HardDrive className="h-5 w-5 animate-pulse" />
            </div>
            <div>
              <p className="text-sm font-bold text-zinc-100 flex items-center gap-2">
                Offline Local Mode Active
                <span className="inline-flex items-center rounded-full bg-emerald-500/10 px-2 py-0.5 text-xs font-semibold text-emerald-400 border border-emerald-500/25">
                  100% Secure
                </span>
              </p>
              <p className="text-xs text-zinc-400">
                Data never leaves your system. OCR, Ollama LLM, SQLite repository, and Whisper voice transcription run locally.
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 rounded-lg bg-zinc-950/40 px-3 py-1.5 border border-zinc-800 text-xs text-zinc-400 font-mono">
            <Cpu className="h-3.5 w-3.5 text-teal-400" />
            <span>LLM: Local CPU (Ollama)</span>
          </div>
        </div>

        <div className="mt-6">{children}</div>
      </div>
    </main>
  );
}
