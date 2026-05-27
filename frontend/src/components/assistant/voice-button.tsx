"use client";

import { Mic, Square } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

import { Button } from "@/components/ui/button";
import { Tooltip } from "@/components/ui/tooltip";
import { useRecorder } from "@/hooks/use-recorder";

export function VoiceButton({ disabled, onAudio }: { disabled?: boolean; onAudio: (audio: Blob) => Promise<void> }) {
  const recorder = useRecorder();

  async function toggle() {
    try {
      if (recorder.recording) {
        const audio = await recorder.stop();
        if (audio) await onAudio(audio);
      } else {
        await recorder.start();
      }
    } catch (error) {
      recorder.setError(error instanceof Error ? error.message : "Microphone unavailable");
    }
  }

  return (
    <div className="inline-flex items-center">
      <AnimatePresence mode="wait">
        {recorder.recording ? (
          /* Active Recording Soundwave Capsule */
          <motion.div
            key="recording"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
            className="flex items-center gap-2.5 rounded-xl bg-red-950/40 border border-red-500/25 px-3 py-1.5 shadow-[0_0_20px_rgba(239,68,68,0.15)]"
          >
            <span className="flex h-1.5 w-1.5 shrink-0 rounded-full bg-red-500 animate-ping" />
            <span className="text-[10px] font-black text-red-400 uppercase font-mono tracking-wider">
              REC
            </span>
            <div className="flex items-center h-4 gap-[2px]">
              <span className="wave-bar" />
              <span className="wave-bar" />
              <span className="wave-bar" />
              <span className="wave-bar" />
              <span className="wave-bar" />
            </div>
            <Tooltip label="Stop recording and run OCR/Whisper map">
              <Button
                type="button"
                size="icon"
                variant="destructive"
                className="h-6 w-6 rounded-md hover:bg-red-400 shadow-[0_0_10px_rgba(239,68,68,0.4)]"
                onClick={toggle}
                aria-label="Stop recording"
              >
                <Square className="h-3 w-3" />
              </Button>
            </Tooltip>
          </motion.div>
        ) : (
          /* Standard Sleek Voice Toggle Button */
          <motion.div
            key="idle"
            initial={{ opacity: 0, scale: 0.95 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.95 }}
          >
            <Tooltip label="Speak answers locally and let Ollama fill matching inputs">
              <Button
                type="button"
                disabled={disabled}
                onClick={toggle}
                className="bg-zinc-900 border border-teal-500/20 text-teal-400 hover:bg-teal-950/20 hover:border-teal-500/40 text-xs font-semibold h-9 shadow-sm"
                aria-label="Voice input"
              >
                <Mic className="mr-1.5 h-3.5 w-3.5 text-teal-400" />
                Voice Fill
              </Button>
            </Tooltip>
          </motion.div>
        )}
      </AnimatePresence>
      {recorder.error ? <span className="sr-only">{recorder.error}</span> : null}
    </div>
  );
}
