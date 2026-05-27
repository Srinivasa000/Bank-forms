"use client";

import { Select } from "@/components/ui/select";
import type { Language } from "@/lib/types";

const languages: Array<{ value: Language; label: string }> = [
  { value: "en", label: "English" },
  { value: "te", label: "Telugu" },
  { value: "hi", label: "Hindi" },
  { value: "ta", label: "Tamil" },
  { value: "kn", label: "Kannada" },
];

export function LanguageSelector({ value, onChange }: { value: Language; onChange: (value: Language) => void }) {
  return (
    <Select value={value} onChange={(event) => onChange(event.target.value as Language)} aria-label="Language">
      {languages.map((language) => (
        <option key={language.value} value={language.value} className="bg-zinc-950 text-zinc-200">
          {language.label}
        </option>
      ))}
    </Select>
  );
}

