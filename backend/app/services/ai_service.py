import json
import re
from hashlib import sha1
from typing import Any

import httpx

from app.core.config import Settings
from app.models.schemas import AutofillResponse, DocumentType, FieldType, FormField, Language


LANGUAGE_NAMES = {
    Language.english: "English",
    Language.telugu: "Telugu",
    Language.hindi: "Hindi",
    Language.tamil: "Tamil",
    Language.kannada: "Kannada",
}


class AiService:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def detect_fields(self, ocr_text: str, language: Language, document_type: DocumentType = DocumentType.bank_form) -> tuple[list[FormField], dict[str, Any]]:
        if document_type == DocumentType.medical:
            insights = await self.medical_insights(ocr_text, language)
            fields = self._medical_fields(insights, ocr_text)
            return fields, insights

        prompt = f"""
You are an offline document intelligence model running locally through Ollama.
Extract fillable fields from OCR text for an Indian bank form.
Return ONLY valid JSON with this schema:
{{
  "fields": [
    {{
      "id": "snake_case_unique",
      "label": "Original label",
      "type": "text|number|date|email|phone|account_number|ifsc|pan|aadhaar|address|signature|checkbox",
      "required": true,
      "repeated_key": "canonical shared key or null",
      "placeholder": "short example",
      "confidence": 0.0,
      "validation_hint": "short rule"
    }}
  ]
}}
Rules:
- Never invent account numbers, Aadhaar, PAN, IFSC, dates, or signatures.
- Prefer exact labels from OCR.
- Use {LANGUAGE_NAMES[language]} only for explanation planning, not for IDs.
OCR TEXT:
{ocr_text[:12000]}
"""
        data = await self._json_response(prompt)
        fields = data.get("fields", [])
        try:
            parsed = [FormField(**field) for field in fields][:80]
            return (parsed or self._heuristic_fields(ocr_text), {})
        except Exception:
            return (self._heuristic_fields(ocr_text), {})

    async def medical_insights(self, ocr_text: str, language: Language) -> dict[str, Any]:
        prompt = f"""
You are an offline medical document explainer. Explain a prescription, lab report, or discharge note in simple {LANGUAGE_NAMES[language]}.
Return ONLY valid JSON:
{{
  "summary": "simple non-diagnostic summary",
  "medicines": [
    {{"name": "medicine name", "purpose": "why it may be prescribed", "dosage": "dosage from document only", "side_effects": ["common side effect"], "cautions": ["safe caution"]}}
  ],
  "reports": [
    {{"name": "test/report", "value": "value from document", "meaning": "simple explanation", "follow_up": "ask doctor when relevant"}}
  ],
  "warnings": ["urgent or safety warning if explicitly indicated"]
}}
Safety rules:
- Do not diagnose.
- Do not change dosage.
- If text is unclear, say to confirm with a qualified doctor.
- Use only values found in OCR text.
OCR TEXT:
{ocr_text[:12000]}
"""
        data = await self._json_response(prompt)
        if data:
            return data
        return {
            "summary": self._fallback_medical_summary(language),
            "medicines": self._heuristic_medicines(ocr_text),
            "reports": [],
            "warnings": ["Confirm unclear OCR text with a qualified doctor before taking action."],
        }

    async def explain_field(self, field: FormField, language: Language, document_type: DocumentType = DocumentType.bank_form) -> str:
        prompt = f"""
Explain this {'medical document item' if document_type == DocumentType.medical else 'bank form field'} to a non-technical user in {LANGUAGE_NAMES[language]}.
Use 1-2 short sentences. Include what value is needed and one safety caution if useful.
Never invent government IDs or medical advice.
Field JSON:
{field.model_dump_json()}
"""
        text = await self._text_response(prompt)
        return text.strip() or self._fallback_explanation(field, language, document_type)

    async def autofill(self, fields: list[FormField], answers: dict[str, str], active_field_id: str | None) -> AutofillResponse:
        updated = dict(answers)
        changed: list[str] = []
        by_repeated_key: dict[str, str] = {}

        for field in fields:
            value = updated.get(field.id)
            if field.repeated_key and value:
                by_repeated_key[field.repeated_key] = value

        for field in fields:
            if field.repeated_key and not updated.get(field.id) and by_repeated_key.get(field.repeated_key):
                updated[field.id] = by_repeated_key[field.repeated_key]
                changed.append(field.id)

        if active_field_id:
            prompt = f"""
Suggest safe autofill values only when strongly implied by existing answers.
Return ONLY JSON: {{"answers":{{"field_id":"value"}}}}
Never invent government IDs, account numbers, dates, signatures, medicine dosage, or report values.
Fields: {[field.model_dump() for field in fields]}
Answers: {answers}
Active field: {active_field_id}
"""
            data = await self._json_response(prompt)
            for field_id, value in data.get("answers", {}).items():
                if value and not updated.get(field_id):
                    updated[field_id] = str(value)
                    changed.append(field_id)

        return AutofillResponse(answers=updated, changed_fields=sorted(set(changed)))

    async def assistant_reply(
        self,
        fields: list[FormField],
        answers: dict[str, str],
        message: str,
        language: Language,
        document_type: DocumentType = DocumentType.bank_form,
        insights: dict[str, Any] | None = None,
    ) -> tuple[str, dict[str, str]]:
        prompt = f"""
You are a local offline assistant for Indian {'medical documents' if document_type == DocumentType.medical else 'bank forms'}.
Reply in {LANGUAGE_NAMES[language]}.
Return ONLY JSON: {{"message":"reply","suggested_answers":{{"field_id":"value"}}}}
Rules:
- Do not invent sensitive IDs, account details, medicine dosage, or report values.
- For medical content, explain simply and ask the user to consult a qualified doctor for decisions.
Fields: {[field.model_dump() for field in fields]}
Current answers: {answers}
Medical insights if any: {insights or {}}
User message: {message}
"""
        data = await self._json_response(prompt)
        return (
            str(data.get("message") or self._fallback_assistant(document_type)),
            {str(k): str(v) for k, v in data.get("suggested_answers", {}).items()},
        )

    async def map_transcript_to_answers(self, fields: list[FormField], transcript: str, language: Language) -> dict[str, str]:
        prompt = f"""
Map this voice transcript to document fields. Return ONLY JSON: {{"answers":{{"field_id":"value"}}}}.
Only fill fields explicitly present in the transcript.
Never invent IDs, account numbers, dates, medicine dosage, or lab values.
Language: {LANGUAGE_NAMES[language]}
Fields: {[field.model_dump() for field in fields]}
Transcript: {transcript}
"""
        data = await self._json_response(prompt)
        return {str(k): str(v) for k, v in data.get("answers", {}).items()}

    async def _text_response(self, prompt: str) -> str:
        try:
            async with httpx.AsyncClient(timeout=self.settings.ollama_timeout_seconds) as client:
                response = await client.post(
                    f"{self.settings.ollama_base_url.rstrip('/')}/api/generate",
                    json={
                        "model": self.settings.ollama_model,
                        "prompt": prompt,
                        "stream": False,
                        "format": "json",
                        "options": {"temperature": 0.1, "num_ctx": 4096},
                    },
                )
                response.raise_for_status()
                return str(response.json().get("response", "")).strip()
        except Exception:
            return ""

    async def _json_response(self, prompt: str) -> dict:
        text = await self._text_response(prompt)
        if not text:
            return {}
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", text, flags=re.S)
            if not match:
                return {}
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                return {}

    def _heuristic_fields(self, ocr_text: str) -> list[FormField]:
        labels: list[str] = []
        for line in ocr_text.splitlines():
            candidate = line.strip(" :-_\t")
            if 2 < len(candidate) < 80 and re.search(r"name|account|ifsc|branch|mobile|phone|email|address|date|pan|aadhaar|signature|nominee|amount", candidate, re.I):
                labels.append(candidate)
        if not labels:
            labels = ["Full Name", "Account Number", "IFSC Code", "Mobile Number", "Email Address", "Address", "Date", "Signature"]
        return [self._field_from_label(label) for label in labels[:40]]

    def _medical_fields(self, insights: dict[str, Any], ocr_text: str) -> list[FormField]:
        fields: list[FormField] = []
        for index, medicine in enumerate(insights.get("medicines") or []):
            name = str(medicine.get("name") or f"Medicine {index + 1}")
            fields.append(FormField(id=self._field_id(f"medicine_{name}"), label=name, type=FieldType.medicine, required=False, confidence=0.7, explanation=medicine.get("purpose")))
            if medicine.get("dosage"):
                fields.append(FormField(id=self._field_id(f"dosage_{name}"), label=f"Dosage - {name}", type=FieldType.dosage, required=False, confidence=0.7, value=str(medicine.get("dosage"))))
        for index, report in enumerate(insights.get("reports") or []):
            name = str(report.get("name") or f"Report {index + 1}")
            fields.append(FormField(id=self._field_id(f"report_{name}"), label=name, type=FieldType.report_value, required=False, confidence=0.7, value=str(report.get("value") or "")))
        return fields or [FormField(id="medical_summary", label="Medical Summary", type=FieldType.text, required=False, confidence=0.45, explanation=self._fallback_medical_summary(Language.english))]

    def _heuristic_medicines(self, ocr_text: str) -> list[dict[str, Any]]:
        medicines: list[dict[str, Any]] = []
        for line in ocr_text.splitlines():
            if re.search(r"\b(tab|tablet|cap|capsule|syrup|inj|injection|mg|ml)\b", line, re.I):
                medicines.append({"name": line.strip()[:80], "purpose": "Medicine found in prescription text.", "dosage": "", "side_effects": [], "cautions": ["Confirm with your doctor or pharmacist."]})
        return medicines[:12]

    def _field_from_label(self, label: str) -> FormField:
        field_type = self._infer_type(label)
        return FormField(
            id=self._field_id(label),
            label=label,
            type=field_type,
            required=field_type != FieldType.signature,
            repeated_key=self._repeated_key(label),
            placeholder=self._placeholder(field_type),
            confidence=0.58,
            validation_hint=self._validation_hint(field_type),
        )

    def _field_id(self, label: str) -> str:
        slug = re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")[:36] or "field"
        digest = sha1(label.encode("utf-8")).hexdigest()[:6]
        return f"{slug}_{digest}"

    def _infer_type(self, label: str) -> FieldType:
        lower = label.lower()
        checks = [
            ("ifsc", FieldType.ifsc), ("pan", FieldType.pan), ("aadhaar", FieldType.aadhaar),
            ("account", FieldType.account_number), ("mobile", FieldType.phone), ("phone", FieldType.phone),
            ("email", FieldType.email), ("date", FieldType.date), ("address", FieldType.address),
            ("signature", FieldType.signature), ("medicine", FieldType.medicine), ("dosage", FieldType.dosage),
        ]
        return next((field_type for needle, field_type in checks if needle in lower), FieldType.text)

    def _repeated_key(self, label: str) -> str | None:
        lower = label.lower()
        for key in ("name", "mobile", "phone", "email", "address", "account"):
            if key in lower:
                return key
        return None

    def _placeholder(self, field_type: FieldType) -> str | None:
        return {
            FieldType.ifsc: "HDFC0001234",
            FieldType.pan: "ABCDE1234F",
            FieldType.aadhaar: "123412341234",
            FieldType.phone: "9876543210",
            FieldType.email: "name@example.com",
            FieldType.date: "DD/MM/YYYY",
        }.get(field_type)

    def _validation_hint(self, field_type: FieldType) -> str | None:
        return {
            FieldType.ifsc: "Four letters, zero, then six alphanumeric characters.",
            FieldType.pan: "Five letters, four digits, one letter.",
            FieldType.aadhaar: "Twelve digits.",
            FieldType.phone: "Ten digit Indian mobile number.",
            FieldType.account_number: "Usually 9 to 18 digits.",
        }.get(field_type)

    def _fallback_explanation(self, field: FormField, language: Language, document_type: DocumentType) -> str:
        if document_type == DocumentType.medical:
            return f"{field.label}: confirm this medicine, dosage, or report value with a qualified doctor before acting."
        return f"Enter the correct {field.label}. Check it against your bank record before submitting."

    def _fallback_medical_summary(self, language: Language) -> str:
        return "This document appears to contain medical information. Confirm medicines, dosage, and report values with a qualified doctor."

    def _fallback_assistant(self, document_type: DocumentType) -> str:
        if document_type == DocumentType.medical:
            return "I can explain medicines, dosage, and reports in simple language, but please confirm decisions with a qualified doctor."
        return "I can explain fields, check missing details, and prepare structured JSON for export."

