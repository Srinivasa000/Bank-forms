import * as React from "react";

import { cn } from "@/lib/utils";

export const Select = React.forwardRef<HTMLSelectElement, React.SelectHTMLAttributes<HTMLSelectElement>>(
  ({ className, children, ...props }, ref) => (
    <select
      ref={ref}
      className={cn(
        "h-10 rounded-xl border border-zinc-800 bg-zinc-950/60 text-zinc-200 px-3 text-sm font-semibold outline-none transition focus:border-teal-500 focus:ring-1 focus:ring-teal-500/20 cursor-pointer hover:bg-zinc-900/40",
        className,
      )}
      {...props}
    >
      {children}
    </select>
  ),
);
Select.displayName = "Select";

