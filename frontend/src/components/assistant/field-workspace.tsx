"use client";

import { useEffect } from "react";
import { motion } from "framer-motion";
import { BadgeCheck, ChevronLeft, ChevronRight, CircleHelp, Download, Sparkles } from "lucide-react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Tooltip } from "@/components/ui/tooltip";
import { VoiceButton } from "@/components/assistant/voice-button";
import { FormPreview } from "@/components/assistant/form-preview";
import type { FormDocument, ValidationIssue } from "@/lib/types";
import { cn } from "@/lib/utils";

type Props = {
  document: FormDocument;
  answers: Record<string, string>;
  issues: ValidationIssue[];
  activeFieldId: string | null;
  onActiveField: (fieldId: string) => void;
  onAnswer: (fieldId: string, value: string) => void;
  onExplain: (fieldId: string) => void;
  onAutofill: () => void;
  onValidate: () => void;
  onExport: () => void;
  onVoice: (audio: Blob) => Promise<void>;
  exportUrl: string | null;
};

export function FieldWorkspace({
  document,
  answers,
  issues,
  activeFieldId,
  onActiveField,
  onAnswer,
  onExplain,
  onAutofill,
  onValidate,
  onExport,
  onVoice,
  exportUrl,
}: Props) {
  const issueByField = new Map(issues.map((issue) => [issue.field_id, issue]));
  const completed = document.fields.filter((field) => answers[field.id]).length;
  const activeIndex = Math.max(0, document.fields.findIndex((field) => field.id === activeFieldId));
  const activeStep = document.fields[activeIndex];

  // Auto-scroll active card into view in the list pane
  useEffect(() => {
    if (activeFieldId) {
      const element = window.document.getElementById(`field-card-${activeFieldId}`);
      if (element) {
        element.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    }
  }, [activeFieldId]);

  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,1.3fr)_1fr] items-start">
      {/* LEFT PANE: Form Preview Canvas (60%) */}
      <FormPreview
        document={document}
        answers={answers}
        activeFieldId={activeFieldId}
        onActiveField={onActiveField}
      />

      {/* RIGHT PANE: Interactive Field List Checklist & Controls (40%) */}
      <div className="glass rounded-2xl border border-zinc-800 p-4 lg:p-5 shadow-[0_20px_50px_rgba(0,0,0,0.5)]">
        {/* Workspace Action Toolbar */}
        <div className="mb-4 border-b border-zinc-850 pb-4">
          <div className="mb-3 flex items-center justify-between">
            <div>
              <span className="text-[11px] font-bold tracking-wider text-teal-400 uppercase font-mono">
                Field Coordinator
              </span>
              <p className="text-xs text-zinc-400">{completed} of {document.fields.length} filled</p>
            </div>
            <div className="flex items-center gap-1.5 bg-zinc-950/60 p-1 border border-zinc-850 rounded-lg">
              <Button
                variant="ghost"
                size="icon"
                className="h-7 w-7 text-zinc-400 hover:text-white rounded-md hover:bg-zinc-800"
                disabled={activeIndex <= 0}
                onClick={() => onActiveField(document.fields[activeIndex - 1].id)}
                aria-label="Previous field"
              >
                <ChevronLeft className="h-4 w-4" />
              </Button>
              <span className="text-xs font-bold text-zinc-300 px-2 min-w-10 text-center font-mono">
                {activeStep ? `${activeIndex + 1}/${document.fields.length}` : "0/0"}
              </span>
              <Button
                variant="ghost"
                size="icon"
                className="h-7 w-7 text-zinc-400 hover:text-white rounded-md hover:bg-zinc-800"
                disabled={activeIndex >= document.fields.length - 1}
                onClick={() => onActiveField(document.fields[activeIndex + 1].id)}
                aria-label="Next field"
              >
                <ChevronRight className="h-4 w-4" />
              </Button>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <VoiceButton onAudio={onVoice} />
            
            <Button 
              variant="secondary" 
              onClick={onAutofill}
              className="bg-zinc-900 border border-teal-500/20 text-teal-400 hover:bg-teal-950/30 hover:border-teal-500/40 text-xs font-semibold h-9"
            >
              <Sparkles className="mr-1.5 h-3.5 w-3.5 text-teal-400" />
              Autofill
            </Button>
            
            <Button 
              variant="outline" 
              onClick={onValidate}
              className="bg-zinc-900 border border-emerald-500/20 text-emerald-400 hover:bg-emerald-950/30 hover:border-emerald-500/40 text-xs font-semibold h-9"
            >
              <BadgeCheck className="mr-1.5 h-3.5 w-3.5 text-emerald-400" />
              Validate
            </Button>
            
            <Button 
              onClick={onExport}
              className="bg-teal-500 hover:bg-teal-400 text-zinc-950 font-bold text-xs h-9 shadow-[0_0_15px_rgba(20,184,166,0.15)]"
            >
              <Download className="mr-1.5 h-3.5 w-3.5 text-zinc-950" />
              Export JSON
            </Button>
          </div>
        </div>

        {exportUrl && (
          <motion.div 
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            className="mb-4"
          >
            <a 
              className="inline-flex w-full items-center justify-center rounded-xl bg-emerald-500 text-zinc-950 font-bold px-4 py-2 text-sm shadow-[0_0_15px_rgba(16,185,129,0.2)] hover:bg-emerald-400 transition" 
              href={exportUrl} 
              target="_blank" 
              rel="noreferrer"
            >
              <Download className="mr-2 h-4 w-4" />
              Open Completed Export Packet JSON
            </a>
          </motion.div>
        )}


        {/* Scrollable checklist of inputs */}
        <div className="space-y-3 overflow-y-auto max-h-[460px] pr-1 scrollbar-thin">
          {document.fields.map((field, index) => {
            const issue = issueByField.get(field.id);
            const active = activeFieldId === field.id;
            const multiline = field.type === "address" || field.type === "signature";
            
            return (
              <motion.div
                key={field.id}
                id={`field-card-${field.id}`}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: Math.min(index * 0.02, 0.3) }}
                className={cn(
                  "rounded-xl border p-3 transition-all duration-300",
                  active 
                    ? "field-ring border-teal-500 bg-zinc-900/60" 
                    : "border-zinc-800 bg-zinc-950/20 hover:border-zinc-700/80 hover:bg-zinc-900/10"
                )}
              >
                <div className="mb-2 flex items-start justify-between gap-3">
                  <label 
                    className="min-w-0 text-xs font-semibold text-zinc-200 cursor-pointer" 
                    onClick={() => onActiveField(field.id)}
                  >
                    {field.label}
                    {field.required ? <span className="text-red-500"> *</span> : null}
                  </label>
                  
                  <div className="flex shrink-0 items-center gap-1.5">
                    <span className="rounded bg-zinc-900 px-1.5 py-0.5 text-[9px] font-mono text-zinc-400 border border-zinc-800">
                      {field.type.replace("_", " ")}
                    </span>
                    <Tooltip label={field.explanation || field.validation_hint || "Request AI Explanation"}>
                      <button
                        type="button"
                        className="rounded p-0.5 text-zinc-500 hover:text-teal-400 hover:bg-zinc-800 transition"
                        onMouseEnter={() => !field.explanation && onExplain(field.id)}
                        onClick={() => onExplain(field.id)}
                        aria-label={`Explain ${field.label}`}
                      >
                        <CircleHelp className="h-3.5 w-3.5" />
                      </button>
                    </Tooltip>
                  </div>
                </div>

                {multiline ? (
                  <Textarea
                    id={field.id}
                    value={answers[field.id] ?? ""}
                    placeholder={field.placeholder ?? "Enter text..."}
                    onFocus={() => onActiveField(field.id)}
                    onChange={(event) => onAnswer(field.id, event.target.value)}
                    className="min-h-16 text-xs bg-zinc-950/80 border-zinc-800 text-zinc-100 placeholder:text-zinc-650 focus-visible:ring-teal-500"
                  />
                ) : (
                  <Input
                    id={field.id}
                    value={answers[field.id] ?? ""}
                    placeholder={field.placeholder ?? "Enter value..."}
                    onFocus={() => onActiveField(field.id)}
                    onChange={(event) => onAnswer(field.id, event.target.value)}
                    className="h-9 text-xs bg-zinc-950/80 border-zinc-800 text-zinc-100 placeholder:text-zinc-650 focus-visible:ring-teal-500"
                  />
                )}

                {issue && (
                  <p className="mt-1.5 text-[10px] font-medium text-red-400 flex items-center gap-1">
                    ⚠️ {issue.message}
                  </p>
                )}
              </motion.div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
