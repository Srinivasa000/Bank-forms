"use client";

import { FormEvent, useEffect, useRef, useState } from "react";
import { Bot, Cpu, SendHorizonal, Sparkles } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

import { Textarea } from "@/components/ui/textarea";
import type { ChatMessage } from "@/lib/types";
import { cn } from "@/lib/utils";

export function AiSidebar({
  disabled,
  messages,
  onSend,
}: {
  disabled: boolean;
  messages: ChatMessage[];
  onSend: (message: string) => Promise<void>;
}) {
  const [draft, setDraft] = useState("");
  const [sending, setSending] = useState(false);
  const scrollContainerRef = useRef<HTMLDivElement | null>(null);

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    if (scrollContainerRef.current) {
      scrollContainerRef.current.scrollTop = scrollContainerRef.current.scrollHeight;
    }
  }, [messages, sending]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!draft.trim()) return;
    setSending(true);
    try {
      await onSend(draft.trim());
      setDraft("");
    } finally {
      setSending(false);
    }
  }

  // Pre-configured quick prompt suggestion pills
  const suggestions = [
    { label: "Validate Form", text: "Please validate my answers and point out any errors." },
    { label: "Explain Active Field", text: "What information is required for the active field?" },
    { label: "Autofill Safely", text: "Run autofill to complete matching repeated fields." },
  ];

  async function handleSuggestionClick(text: string) {
    if (disabled || sending) return;
    setSending(true);
    try {
      await onSend(text);
    } finally {
      setSending(false);
    }
  }

  return (
    <aside className="glass flex h-[620px] max-h-[85vh] flex-col rounded-2xl p-4 border border-zinc-800/80 shadow-[0_20px_50px_rgba(0,0,0,0.5)] lg:sticky lg:top-6">
      {/* Sidebar Header */}
      <div className="mb-4 flex items-center justify-between border-b border-zinc-800/60 pb-3">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-teal-500/20 bg-teal-950/40 text-teal-400 shadow-[0_0_15px_rgba(20,184,166,0.1)]">
            <Bot className="h-5 w-5" />
          </div>
          <div>
            <h2 className="text-sm font-bold text-white font-outfit">GenAI Local Assistant</h2>
            <p className="text-xs text-zinc-400 flex items-center gap-1">
              <Cpu className="h-3 w-3 text-emerald-400" />
              Ollama Active
            </p>
          </div>
        </div>
        <span className="inline-flex h-2 w-2 rounded-full bg-emerald-500 shadow-[0_0_8px_#10b981]" />
      </div>

      {/* Messages Scroll Area */}
      <div 
        ref={scrollContainerRef}
        className="flex-1 space-y-4 overflow-y-auto pr-1"
      >
        <AnimatePresence initial={false}>
          {messages.map((message) => {
            const isBot = message.role === "assistant";
            return (
              <motion.div
                key={message.id}
                initial={{ opacity: 0, y: 10, scale: 0.98 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                transition={{ duration: 0.2 }}
                className={cn(
                  "flex w-full gap-3",
                  isBot ? "justify-start" : "justify-end"
                )}
              >
                {isBot && (
                  <div className="flex h-7 w-7 shrink-0 select-none items-center justify-center rounded-lg border border-teal-500/30 bg-teal-950/50 text-teal-400 text-xs">
                    <Bot className="h-4 w-4" />
                  </div>
                )}
                <div
                  className={cn(
                    "max-w-[85%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed shadow-sm font-medium",
                    isBot 
                      ? "bg-zinc-900/50 border border-zinc-800 text-zinc-200 rounded-tl-none" 
                      : "bg-teal-500 text-zinc-950 font-semibold shadow-[0_4px_12px_rgba(20,184,166,0.15)] rounded-tr-none"
                  )}
                >
                  {message.content}
                </div>
              </motion.div>
            );
          })}
        </AnimatePresence>

        {/* Visual Typing Indicator */}
        {sending && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="flex items-center gap-3 justify-start"
          >
            <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg border border-teal-500/30 bg-teal-950/50 text-teal-400">
              <Bot className="h-4 w-4" />
            </div>
            <div className="bg-zinc-900/40 border border-zinc-800/80 rounded-2xl rounded-tl-none px-4 py-3 flex items-center gap-1">
              <span className="typing-dot" />
              <span className="typing-dot" />
              <span className="typing-dot" />
            </div>
          </motion.div>
        )}
      </div>

      {/* Suggested Chips */}
      {!disabled && !sending && messages.length <= 2 && (
        <div className="mt-3 flex flex-wrap gap-2 border-t border-zinc-850 pt-3">
          {suggestions.map((sug, idx) => (
            <button
              key={idx}
              type="button"
              onClick={() => handleSuggestionClick(sug.text)}
              className="inline-flex items-center gap-1 rounded-full border border-zinc-800 hover:border-teal-500/35 bg-zinc-900/30 hover:bg-teal-950/20 px-2.5 py-1 text-xs text-zinc-400 hover:text-teal-400 transition duration-300"
            >
              <Sparkles className="h-3 w-3 text-teal-400" />
              {sug.label}
            </button>
          ))}
        </div>
      )}

      {/* Chat Input form */}
      <form onSubmit={submit} className="mt-4 border-t border-zinc-800/60 pt-3 space-y-2">
        <div className="relative flex items-center">
          <Textarea
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                submit(event);
              }
            }}
            disabled={disabled || sending}
            placeholder={disabled ? "Upload form to enable assistant..." : "Ask me anything about this document..."}
            className="min-h-[56px] w-full resize-none rounded-xl border-zinc-800 bg-zinc-950/70 py-3 pl-3 pr-12 text-sm text-zinc-200 placeholder:text-zinc-500 focus-visible:ring-teal-500"
          />
          <button
            type="submit"
            disabled={disabled || sending || !draft.trim()}
            className={cn(
              "absolute right-3 top-1/2 -translate-y-1/2 flex h-9 w-9 items-center justify-center rounded-lg border transition duration-300",
              draft.trim() && !disabled && !sending
                ? "bg-teal-500 border-teal-400 text-zinc-950 shadow-[0_0_10px_rgba(20,184,166,0.2)] hover:bg-teal-400"
                : "bg-zinc-900 border-zinc-800 text-zinc-600 cursor-not-allowed"
            )}
            aria-label="Send message"
          >
            <SendHorizonal className="h-4.5 w-4.5" />
          </button>
        </div>
      </form>
    </aside>
  );
}
