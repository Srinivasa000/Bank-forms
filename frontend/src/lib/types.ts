export type Language = "en" | "te" | "hi" | "ta" | "kn";
export type DocumentType = "bank_form" | "medical";

export type FieldType =
  | "text"
  | "number"
  | "date"
  | "email"
  | "phone"
  | "account_number"
  | "ifsc"
  | "pan"
  | "aadhaar"
  | "address"
  | "signature"
  | "checkbox"
  | "medicine"
  | "dosage"
  | "report_value";

export type FormField = {
  id: string;
  label: string;
  type: FieldType;
  required: boolean;
  repeated_key?: string | null;
  placeholder?: string | null;
  value?: string | null;
  confidence: number;
  page?: number | null;
  bbox?: number[] | null;
  explanation?: string | null;
  validation_hint?: string | null;
};

export type FormDocument = {
  id: string;
  file_name: string;
  file_path: string;
  file_type: string;
  status: string;
  document_type: DocumentType;
  language: Language;
  ocr_text?: string | null;
  fields: FormField[];
  answers: Record<string, string>;
  validation: Record<string, unknown>;
  insights: Record<string, unknown>;
  export_path?: string | null;
};

export type ValidationIssue = {
  field_id: string;
  severity: "error" | "warning";
  message: string;
};

export type ValidationResult = {
  valid: boolean;
  issues: ValidationIssue[];
  normalized_answers: Record<string, string>;
};

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
};
