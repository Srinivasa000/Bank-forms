import json
from datetime import datetime, timezone
from typing import Any

from app.models.schemas import FormDocument, ValidationResult


class JsonExportService:
    def build_completed_document(self, document: FormDocument, answers: dict[str, str], validation: ValidationResult) -> dict[str, Any]:
        return {
            "document_id": str(document.id),
            "document_type": document.document_type.value,
            "file_name": document.file_name,
            "language": document.language.value,
            "status": "completed",
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "fields": [field.model_dump(mode="json") for field in document.fields],
            "answers": answers,
            "validation": validation.model_dump(mode="json"),
            "medical_insights": document.insights,
            "ocr_text": document.ocr_text,
            "source_file_path": document.file_path,
        }

    def to_bytes(self, data: dict[str, Any]) -> bytes:
        return json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")

