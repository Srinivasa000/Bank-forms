"use client";

import { AlertCircle } from "lucide-react";

import { AiSidebar } from "@/components/assistant/ai-sidebar";
import { AppShell } from "@/components/assistant/app-shell";
import { FieldWorkspace } from "@/components/assistant/field-workspace";
import { PipelineProgress } from "@/components/assistant/pipeline-progress";
import { UploadDropzone } from "@/components/assistant/upload-dropzone";
import { Badge } from "@/components/ui/badge";
import { useBankFormAssistant } from "@/hooks/use-bank-form-assistant";

export default function Home() {
  const assistant = useBankFormAssistant();
  const busy = ["uploading", "ocr", "detecting", "validating", "exporting"].includes(assistant.stage);

  return (
    <AppShell language={assistant.language} onLanguage={assistant.setLanguage}>
      <div className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_360px]">
        <section className="space-y-5">
          <PipelineProgress progress={assistant.progress} />

          {assistant.error ? (
            <div className="flex items-start gap-2 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-700">
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              {assistant.error}
            </div>
          ) : null}

          {!assistant.document ? (
            <UploadDropzone busy={busy} onUpload={assistant.upload} />
          ) : (
            <FieldWorkspace
              document={assistant.document}
              answers={assistant.answers}
              issues={assistant.issues}
              activeFieldId={assistant.activeFieldId}
              onActiveField={assistant.setActiveFieldId}
              onAnswer={assistant.updateAnswer}
              onExplain={assistant.explain}
              onAutofill={assistant.autofill}
              onValidate={assistant.validate}
              onExport={assistant.exportPdf}
              onVoice={assistant.submitVoice}
              exportUrl={assistant.exportUrl}
            />
          )}
        </section>

        <section className="space-y-5">
          <div className="glass rounded-lg p-4">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="text-sm font-bold">Workspace</h2>
              <Badge>{assistant.stage}</Badge>
            </div>
            <div className="grid grid-cols-3 gap-2 text-center text-xs">
              <div className="rounded-md bg-white/60 p-3">
                <p className="text-lg font-black">{assistant.document?.fields.length ?? 0}</p>
                <p className="text-muted-foreground">Fields</p>
              </div>
              <div className="rounded-md bg-white/60 p-3">
                <p className="text-lg font-black">{Object.values(assistant.answers).filter(Boolean).length}</p>
                <p className="text-muted-foreground">Filled</p>
              </div>
              <div className="rounded-md bg-white/60 p-3">
                <p className="text-lg font-black">{assistant.issues.length}</p>
                <p className="text-muted-foreground">Issues</p>
              </div>
            </div>
          </div>

          <AiSidebar disabled={!assistant.document} messages={assistant.messages} onSend={assistant.sendAssistantMessage} />
        </section>
      </div>
    </AppShell>
  );
}
