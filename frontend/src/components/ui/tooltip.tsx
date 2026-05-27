"use client";

import { cn } from "@/lib/utils";

export function Tooltip({ label, children, className }: { label: string; children: React.ReactNode; className?: string }) {
  return (
    <span className={cn("group relative inline-flex", className)}>
      {children}
      <span className="pointer-events-none absolute bottom-full left-1/2 z-20 mb-2 hidden w-64 -translate-x-1/2 rounded-md border border-border bg-white p-3 text-xs leading-relaxed text-foreground shadow-xl group-hover:block">
        {label}
      </span>
    </span>
  );
}

