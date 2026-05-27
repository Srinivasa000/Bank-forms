import json
from uuid import UUID

from app.core.config import Settings
from app.db.sqlite import get_connection
from app.models.schemas import DocumentType, FormDocument, FormField, Language, ValidationResult


class FormRepository:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def create_document(
        self,
        *,
        document_id: UUID,
        user_id: UUID,
        file_name: str,
        file_path: str,
        file_type: str,
        document_type: DocumentType,
        language: Language,
        ocr_text: str,
        fields: list[FormField],
        insights: dict | None = None,
    ) -> FormDocument:
        payload = {
            "id": str(document_id),
            "user_id": str(user_id),
            "file_name": file_name,
            "file_path": file_path,
            "file_type": file_type,
            "document_type": document_type.value,
            "status": "processed",
            "language": language.value,
            "ocr_text": ocr_text,
            "fields": json.dumps([field.model_dump(mode="json") for field in fields], ensure_ascii=False),
            "answers": "{}",
            "validation": "{}",
            "insights": json.dumps(insights or {}, ensure_ascii=False),
        }
        with get_connection(self.settings) as connection:
            connection.execute(
                """
                insert into form_documents
                (id, user_id, file_name, file_path, file_type, document_type, status, language, ocr_text, fields, answers, validation, insights)
                values (:id, :user_id, :file_name, :file_path, :file_type, :document_type, :status, :language, :ocr_text, :fields, :answers, :validation, :insights)
                """,
                payload,
            )
            connection.commit()
        return self.get_document(document_id, user_id)

    def get_document(self, document_id: UUID, user_id: UUID) -> FormDocument:
        with get_connection(self.settings) as connection:
            row = connection.execute(
                "select * from form_documents where id = ? and user_id = ?",
                (str(document_id), str(user_id)),
            ).fetchone()
        if not row:
            raise KeyError(f"Document {document_id} not found")
        return self._to_document(dict(row))

    def update_answers(self, document_id: UUID, user_id: UUID, answers: dict[str, str], validation: ValidationResult | None = None) -> FormDocument:
        validation_json = json.dumps(validation.model_dump(mode="json") if validation else {}, ensure_ascii=False)
        with get_connection(self.settings) as connection:
            connection.execute(
                """
                update form_documents
                set answers = ?, validation = ?, updated_at = current_timestamp
                where id = ? and user_id = ?
                """,
                (json.dumps(answers, ensure_ascii=False), validation_json, str(document_id), str(user_id)),
            )
            connection.commit()
        return self.get_document(document_id, user_id)

    def update_export(self, document_id: UUID, user_id: UUID, export_path: str) -> FormDocument:
        with get_connection(self.settings) as connection:
            connection.execute(
                """
                update form_documents
                set export_path = ?, status = 'exported', updated_at = current_timestamp
                where id = ? and user_id = ?
                """,
                (export_path, str(document_id), str(user_id)),
            )
            connection.commit()
        return self.get_document(document_id, user_id)

    def add_message(self, form_id: UUID, user_id: UUID, role: str, content: str) -> None:
        with get_connection(self.settings) as connection:
            connection.execute(
                "insert into assistant_messages (form_id, user_id, role, content) values (?, ?, ?, ?)",
                (str(form_id), str(user_id), role, content),
            )
            connection.commit()

    def _to_document(self, row: dict) -> FormDocument:
        return FormDocument(
            id=row["id"],
            file_name=row["file_name"],
            file_path=row["file_path"],
            file_type=row["file_type"],
            status=row["status"],
            document_type=row.get("document_type") or DocumentType.bank_form,
            language=row["language"],
            ocr_text=row.get("ocr_text"),
            fields=[FormField(**field) for field in json.loads(row.get("fields") or "[]")],
            answers=json.loads(row.get("answers") or "{}"),
            validation=json.loads(row.get("validation") or "{}"),
            insights=json.loads(row.get("insights") or "{}"),
            export_path=row.get("export_path"),
        )

