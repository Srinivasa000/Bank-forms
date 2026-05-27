import * as React from "react";

import { cn } from "@/lib/utils";

export const Input = React.forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        "h-10 w-full rounded-md border border-input bg-white/72 px-3 text-sm outline-none transition placeholder:text-muted-foreground focus:border-teal-600 focus:ring-2 focus:ring-teal-700/15",
        className,
      )}
      {...props}
    />
  ),
);
Input.displayName = "Input";

