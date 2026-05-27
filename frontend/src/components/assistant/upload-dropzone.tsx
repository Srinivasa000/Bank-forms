"use client";

import { useCallback, useRef, useState } from "react";
import { motion } from "framer-motion";
import { FileUp, Loader2 } from "lucide-react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

export function UploadDropzone({
  busy,
  onUpload,
}: {
  busy: boolean;
  onUpload: (file: File) => void;
}) {
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef<HTMLInputElement | null>(null);

  const handleFiles = useCallback(
    (files: FileList | null) => {
      const file = files?.[0];
      if (file) onUpload(file);
    },
    [onUpload],
  );

  return (
    <motion.div
      initial={{ opacity: 0, y: 15 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      onDragOver={(event) => {
        event.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(event) => {
        event.preventDefault();
        setDragging(false);
        handleFiles(event.dataTransfer.files);
      }}
      className={cn(
        "glass flex min-h-[290px] flex-col items-center justify-center rounded-2xl border-2 border-dashed p-8 text-center transition-all duration-300",
        dragging 
          ? "border-teal-550 bg-teal-950/20 shadow-[0_0_40px_rgba(20,184,166,0.12)] scale-[1.01]" 
          : "border-zinc-800/80 hover:border-zinc-700 bg-zinc-950/25 hover:bg-zinc-950/30",
      )}
    >
      <div className={cn(
        "mb-5 flex h-16 w-16 items-center justify-center rounded-2xl text-white transition-all duration-300 shadow-md",
        busy 
          ? "bg-teal-600/80 animate-pulse shadow-[0_0_20px_rgba(20,184,166,0.15)]" 
          : "bg-teal-950 border border-teal-500/25 text-teal-400 shadow-[0_0_20px_rgba(20,184,166,0.1)]"
      )}>
        {busy ? <Loader2 className="h-8 w-8 animate-spin" /> : <FileUp className="h-8 w-8" />}
      </div>
      
      <h2 className="text-xl font-bold tracking-tight text-white font-outfit sm:text-2xl">
        Upload Your Bank Form
      </h2>
      <p className="mt-2 max-w-md text-sm leading-relaxed text-zinc-400">
        Drop a PDF, PNG, JPG, or WEBP form here. The local offline assistant will automatically perform OCR, map physical input boxes, and structure fields using local AI.
      </p>

      <input
        ref={inputRef}
        type="file"
        accept=".pdf,image/png,image/jpeg,image/webp"
        className="hidden"
        onChange={(event) => handleFiles(event.target.files)}
      />
      <Button 
        className="mt-6 font-semibold bg-zinc-900 hover:bg-zinc-850 text-white border border-zinc-800" 
        disabled={busy} 
        onClick={() => inputRef.current?.click()}
      >
        <FileUp className="mr-2 h-4 w-4 text-teal-400" />
        Select File
      </Button>
    </motion.div>
  );
}
