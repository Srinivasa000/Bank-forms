import tempfile
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import Response

from app.core.config import Settings, get_settings
from app.core.security import CurrentUser, get_current_user
from app.models.schemas import (
    AssistantMessageRequest,
    AssistantMessageResponse,
    AutofillRequest,
    AutofillResponse,
    DocumentType,
    ExplainRequest,
    ExplainResponse,
    ExportResponse,
    FormDocument,
    Language,
    ValidateRequest,
    ValidationResult,
    VoiceResponse,
)
from app.repositories.forms import FormRepository
from app.services.ai_service import AiService
from app.services.cv_service import CvService
from app.services.json_export_service import JsonExportService
from app.services.ocr_service import OcrService
from app.services.storage_service import StorageService
from app.services.validation_service import ValidationService
from app.services.voice_service import VoiceService

router = APIRouter(prefix="/api/forms", tags=["forms"])
file_router = APIRouter(prefix="/api/files", tags=["files"])


def _repo(settings: Settings) -> FormRepository:
    return FormRepository(settings)


@router.post("/upload", response_model=FormDocument, status_code=status.HTTP_201_CREATED)
async def upload_form(
    file: UploadFile = File(...),
    language: Language = Form(Language.english),
    document_type: DocumentType = Form(DocumentType.bank_form),
    user: CurrentUser = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> FormDocument:
    if file.content_type not in {"application/pdf", "image/png", "image/jpeg", "image/webp"}:
        raise HTTPException(status_code=400, detail="Upload a PDF, PNG, JPEG, or WEBP form.")

    document_id = uuid4()
    suffix = Path(file.filename or "form").suffix or ".bin"
    raw_bytes = await file.read()

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(raw_bytes)
        tmp_path = Path(tmp.name)

    try:
        ocr_text, bboxes = await OcrService(settings).extract_text(tmp_path, file.content_type or "")
        fields, insights = await AiService(settings).detect_fields(ocr_text, language, document_type)
        fields = CvService().map_fields_to_coordinates(fields, bboxes)
        
        object_path = StorageService(settings).upload_bytes(
            user.id,
            f"{document_id}/original{suffix}",
            raw_bytes,
            file.content_type or "application/octet-stream",
        )
        return _repo(settings).create_document(
            document_id=document_id,
            user_id=user.id,
            file_name=file.filename or "bank-form",
            file_path=object_path,
            file_type=file.content_type or "application/octet-stream",
            document_type=document_type,
            language=language,
            ocr_text=ocr_text,
            fields=fields,
            insights=insights,
        )
    finally:
        tmp_path.unlink(missing_ok=True)


@router.get("/{form_id}", response_model=FormDocument)
async def get_form(
    form_id: UUID,
    user: CurrentUser = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> FormDocument:
    return _repo(settings).get_document(form_id, user.id)


@router.post("/{form_id}/explain", response_model=ExplainResponse)
async def explain_field(
    form_id: UUID,
    payload: ExplainRequest,
    user: CurrentUser = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> ExplainResponse:
    document = _repo(settings).get_document(form_id, user.id)
    field = next((item for item in document.fields if item.id == payload.field_id), None)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")
    explanation = await AiService(settings).explain_field(field, payload.language, document.document_type)
    return ExplainResponse(field_id=field.id, explanation=explanation)


@router.post("/{form_id}/validate", response_model=ValidationResult)
async def validate_form(
    form_id: UUID,
    payload: ValidateRequest,
    user: CurrentUser = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> ValidationResult:
    document = _repo(settings).get_document(form_id, user.id)
    result = ValidationService().validate(document.fields, payload.answers)
    _repo(settings).update_answers(form_id, user.id, result.normalized_answers, result)
    return result


@router.post("/{form_id}/autofill", response_model=AutofillResponse)
async def autofill_form(
    form_id: UUID,
    payload: AutofillRequest,
    user: CurrentUser = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> AutofillResponse:
    document = _repo(settings).get_document(form_id, user.id)
    response = await AiService(settings).autofill(document.fields, payload.answers, payload.active_field_id)
    _repo(settings).update_answers(form_id, user.id, response.answers)
    return response


@router.post("/{form_id}/assistant", response_model=AssistantMessageResponse)
async def assistant_message(
    form_id: UUID,
    payload: AssistantMessageRequest,
    user: CurrentUser = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> AssistantMessageResponse:
    repo = _repo(settings)
    document = repo.get_document(form_id, user.id)
    repo.add_message(form_id, user.id, "user", payload.message)
    message, suggested = await AiService(settings).assistant_reply(
        document.fields,
        payload.answers,
        payload.message,
        payload.language,
        document.document_type,
        document.insights,
    )
    repo.add_message(form_id, user.id, "assistant", message)
    return AssistantMessageResponse(message=message, suggested_answers=suggested)


@router.post("/{form_id}/voice", response_model=VoiceResponse)
async def voice_fill(
    form_id: UUID,
    audio: UploadFile = File(...),
    language: Language = Form(Language.english),
    user: CurrentUser = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> VoiceResponse:
    document = _repo(settings).get_document(form_id, user.id)
    transcript = await VoiceService(settings).transcribe(await audio.read(), audio.filename or "voice.webm")
    answers = await AiService(settings).map_transcript_to_answers(document.fields, transcript, language) if transcript else {}
    if answers:
        merged = {**document.answers, **answers}
        _repo(settings).update_answers(form_id, user.id, merged)
    return VoiceResponse(transcript=transcript, answers=answers)


@router.post("/{form_id}/export", response_model=ExportResponse)
async def export_form(
    form_id: UUID,
    payload: ValidateRequest,
    user: CurrentUser = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> ExportResponse:
    repo = _repo(settings)
    document = repo.get_document(form_id, user.id)
    result = ValidationService().validate(document.fields, payload.answers)
    if not result.valid:
        raise HTTPException(status_code=422, detail=[issue.model_dump() for issue in result.issues])

    export_data = JsonExportService().build_completed_document(document, result.normalized_answers, result)
    export_bytes = JsonExportService().to_bytes(export_data)
    export_path = StorageService(settings).upload_bytes(user.id, f"{form_id}/completed.json", export_bytes, "application/json")
    repo.update_export(form_id, user.id, export_path)
    return ExportResponse(export_path=export_path, download_url=StorageService(settings).signed_url(export_path), data=export_data)


@file_router.get("/{file_path:path}", include_in_schema=False)
async def get_local_file(file_path: str, settings: Settings = Depends(get_settings)) -> Response:
    try:
        data = StorageService(settings).read_bytes(file_path)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="File not found") from exc
    media_type = "application/json" if file_path.endswith(".json") else "application/octet-stream"
    return Response(content=data, media_type=media_type)
