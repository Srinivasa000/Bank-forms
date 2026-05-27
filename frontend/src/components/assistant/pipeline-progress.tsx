"use client";

import { motion } from "framer-motion";
import { CheckCircle2, FileSearch, ScanText, UploadCloud } from "lucide-react";

import { Progress } from "@/components/ui/progress";

const steps = [
  { key: "upload", label: "Upload", icon: UploadCloud },
  { key: "ocr", label: "OCR", icon: ScanText },
  { key: "fields", label: "Fields", icon: FileSearch },
  { key: "ready", label: "Ready", icon: CheckCircle2 },
];

export function PipelineProgress({ progress }: { progress: number }) {
  return (
    <div className="glass rounded-lg p-4">
      <div className="mb-3 flex items-center justify-between text-sm font-semibold">
        <span>Local processing pipeline</span>
        <span className="text-teal-700">{progress}%</span>
      </div>
      <Progress value={progress} />
      <div className="mt-4 grid grid-cols-4 gap-2">
        {steps.map((step, index) => {
          const Icon = step.icon;
          const active = progress >= index * 28;
          return (
            <motion.div
              key={step.key}
              animate={{ opacity: active ? 1 : 0.45, y: active ? 0 : 4 }}
              className="flex min-w-0 items-center gap-2 rounded-md bg-white/55 px-2 py-2 text-xs font-medium"
            >
              <Icon className="h-4 w-4 shrink-0 text-teal-700" />
              <span className="truncate">{step.label}</span>
            </motion.div>
          );
        })}
      </div>
    </div>
  );
}
