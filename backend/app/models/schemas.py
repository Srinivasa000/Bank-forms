from enum import Enum
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class Language(str, Enum):
    english = "en"
    telugu = "te"
    hindi = "hi"
    tamil = "ta"
    kannada = "kn"


class FieldType(str, Enum):
    text = "text"
    number = "number"
    date = "date"
    email = "email"
    phone = "phone"
    account_number = "account_number"
    ifsc = "ifsc"
    pan = "pan"
    aadhaar = "aadhaar"
    address = "address"
    signature = "signature"
    checkbox = "checkbox"
    medicine = "medicine"
    dosage = "dosage"
    report_value = "report_value"


class DocumentType(str, Enum):
    bank_form = "bank_form"
    medical = "medical"


class FormField(BaseModel):
    id: str
    label: str
    type: FieldType = FieldType.text
    required: bool = False
    repeated_key: str | None = None
    placeholder: str | None = None
    value: str | None = None
    confidence: float = Field(default=0.0, ge=0, le=1)
    page: int | None = None
    bbox: list[float] | None = None
    explanation: str | None = None
    validation_hint: str | None = None


class ValidationIssue(BaseModel):
    field_id: str
    severity: Literal["error", "warning"]
    message: str


class ValidationResult(BaseModel):
    valid: bool
    issues: list[ValidationIssue] = Field(default_factory=list)
    normalized_answers: dict[str, str] = Field(default_factory=dict)


class FormDocument(BaseModel):
    id: UUID
    file_name: str
    file_path: str
    file_type: str
    status: str
    document_type: DocumentType = DocumentType.bank_form
    language: Language
    ocr_text: str | None = None
    fields: list[FormField] = Field(default_factory=list)
    answers: dict[str, str] = Field(default_factory=dict)
    validation: dict[str, Any] = Field(default_factory=dict)
    insights: dict[str, Any] = Field(default_factory=dict)
    export_path: str | None = None


class ExplainRequest(BaseModel):
    field_id: str
    language: Language


class ExplainResponse(BaseModel):
    field_id: str
    explanation: str


class ValidateRequest(BaseModel):
    answers: dict[str, str]


class AutofillRequest(BaseModel):
    answers: dict[str, str]
    active_field_id: str | None = None


class AutofillResponse(BaseModel):
    answers: dict[str, str]
    changed_fields: list[str]


class AssistantMessageRequest(BaseModel):
    message: str
    language: Language = Language.english
    answers: dict[str, str] = Field(default_factory=dict)


class AssistantMessageResponse(BaseModel):
    message: str
    suggested_answers: dict[str, str] = Field(default_factory=dict)

class VoiceResponse(BaseModel):
    transcript: str
    answers: dict[str, str] = Field(default_factory=dict)

class ExportResponse(BaseModel):
    export_path: str
    download_url: str | None = None
    data: dict[str, Any] = Field(default_factory=dict)
