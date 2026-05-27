"use client";

import type { FormDocument } from "@/lib/types";
import { cn } from "@/lib/utils";

type Props = {
  document: FormDocument;
  answers: Record<string, string>;
  activeFieldId: string | null;
  onActiveField: (fieldId: string) => void;
};

export function FormPreview({ document, answers, activeFieldId, onActiveField }: Props) {
  const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const fileUrl = `${API_URL}/api/files/${document.file_path}`;
  const isPdf = document.file_type === "application/pdf" || document.file_path.toLowerCase().endsWith(".pdf");

  return (
    <div className="glass rounded-2xl border border-zinc-800 p-4 shadow-[0_20px_50px_rgba(0,0,0,0.5)]">
      {/* Visual Preview Header */}
      <div className="mb-3 flex items-center justify-between border-b border-zinc-800/60 pb-2">
        <h3 className="text-sm font-bold text-white font-outfit">Form Interactive Canvas</h3>
        <span className="text-[11px] font-mono text-zinc-400 max-w-44 truncate">{document.file_name}</span>
      </div>

      {/* Frame Container */}
      <div className="relative overflow-hidden rounded-xl bg-zinc-950/70 border border-zinc-800/80 min-h-[460px] flex items-center justify-center">
        {isPdf ? (
          // For vector PDFs, render native PDF viewer
          <embed
            src={fileUrl}
            type="application/pdf"
            className="w-full min-h-[580px] rounded-lg border-0 bg-zinc-900"
          />
        ) : (
          // For scanned forms / photos, display the image and overlay smart bounding boxes
          <div className="relative w-full h-auto overflow-auto max-h-[640px] flex justify-center p-1 scrollbar-thin">
            <div className="relative w-full max-w-full">
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img
                src={fileUrl}
                alt="Form Scanned Preview"
                className="w-full h-auto block select-none rounded-lg opacity-80 grayscale contrast-125 transition duration-500 hover:opacity-95 hover:grayscale-0"
              />
              
              {/* Overlapping interactive boxes */}
              {document.fields.map((field) => {
                if (!field.bbox) return null;
                const [xmin, ymin, xmax, ymax] = field.bbox;
                const left = `${xmin * 100}%`;
                const top = `${ymin * 100}%`;
                const width = `${(xmax - xmin) * 100}%`;
                const height = `${(ymax - ymin) * 100}%`;
                const active = activeFieldId === field.id;
                const value = answers[field.id] || "";

                return (
                  <div
                    key={field.id}
                    className={cn(
                      "absolute border-2 rounded transition-all duration-300 cursor-pointer group flex items-center px-1.5 font-mono text-[9px] overflow-hidden",
                      active
                        ? "border-teal-500 bg-teal-500/10 shadow-[0_0_12px_rgba(20,184,166,0.35)] z-20"
                        : "border-zinc-500/20 bg-zinc-500/5 hover:border-teal-500/50 hover:bg-teal-500/5 z-10"
                    )}
                    style={{ left, top, width, height }}
                    onClick={() => onActiveField(field.id)}
                    title={`${field.label}: ${value || "(empty)"}`}
                  >
                    {/* Dynamic label box hovering */}
                    <span className="absolute -top-4 left-0 scale-0 group-hover:scale-100 origin-bottom-left transition duration-200 bg-zinc-950 border border-teal-500/35 text-teal-400 font-bold px-1.5 py-0.5 rounded text-[8px] tracking-wide whitespace-nowrap shadow-lg z-30">
                      {field.label}
                    </span>
                    
                    {/* Live overlay answer filled into paper coordinates */}
                    {value && (
                      <span className="text-white font-semibold select-none truncate max-w-full bg-zinc-950/80 px-1 border border-zinc-700/30 rounded text-[9px] font-sans">
                        {value}
                      </span>
                    )}
                  </div>
                );
              })}
            </div>
          </div>
        )}
      </div>
      
      {!isPdf && (
        <div className="mt-3 flex items-center justify-between text-[11px] text-zinc-500 px-1">
          <span>💡 Hover boxes to view labels</span>
          <span>Click box to focus input</span>
        </div>
      )}
    </div>
  );
}
