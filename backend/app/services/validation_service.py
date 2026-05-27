import re

from app.models.schemas import FormField, ValidationIssue, ValidationResult


class ValidationService:
    IFSC_PATTERN = re.compile(r"^[A-Z]{4}0[A-Z0-9]{6}$")
    PAN_PATTERN = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
    EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    PHONE_PATTERN = re.compile(r"^[6-9]\d{9}$")
    AADHAAR_PATTERN = re.compile(r"^\d{12}$")

    def validate(self, fields: list[FormField], answers: dict[str, str]) -> ValidationResult:
        issues: list[ValidationIssue] = []
        normalized: dict[str, str] = {}

        for field in fields:
            raw_value = answers.get(field.id, field.value or "")
            value = self._normalize(raw_value)
            if value:
                normalized[field.id] = value

            if field.required and not value:
                issues.append(self._issue(field.id, "error", f"{field.label} is required."))
                continue

            if not value:
                continue

            validator = getattr(self, f"_validate_{field.type.value}", None)
            if validator:
                message = validator(value)
                if message:
                    issues.append(self._issue(field.id, "error", message))

        return ValidationResult(valid=not any(issue.severity == "error" for issue in issues), issues=issues, normalized_answers=normalized)

    def _normalize(self, value: str) -> str:
        return " ".join(str(value).strip().split())

    def _issue(self, field_id: str, severity: str, message: str) -> ValidationIssue:
        return ValidationIssue(field_id=field_id, severity=severity, message=message)

    def _validate_email(self, value: str) -> str | None:
        return None if self.EMAIL_PATTERN.match(value) else "Enter a valid email address."

    def _validate_phone(self, value: str) -> str | None:
        digits = re.sub(r"\D", "", value)[-10:]
        return None if self.PHONE_PATTERN.match(digits) else "Enter a valid 10-digit Indian mobile number."

    def _validate_ifsc(self, value: str) -> str | None:
        return None if self.IFSC_PATTERN.match(value.upper()) else "Enter a valid IFSC code, for example HDFC0001234."

    def _validate_pan(self, value: str) -> str | None:
        return None if self.PAN_PATTERN.match(value.upper()) else "Enter a valid PAN, for example ABCDE1234F."

    def _validate_aadhaar(self, value: str) -> str | None:
        digits = re.sub(r"\D", "", value)
        return None if self.AADHAAR_PATTERN.match(digits) else "Enter a valid 12-digit Aadhaar number."

    def _validate_account_number(self, value: str) -> str | None:
        digits = re.sub(r"\D", "", value)
        return None if 9 <= len(digits) <= 18 else "Account number should usually contain 9 to 18 digits."

    def _validate_number(self, value: str) -> str | None:
        return None if re.fullmatch(r"[\d,.]+", value) else "Enter a numeric value."

    def _validate_date(self, value: str) -> str | None:
        return None if re.fullmatch(r"\d{2}[-/]\d{2}[-/]\d{4}|\d{4}-\d{2}-\d{2}", value) else "Use DD/MM/YYYY or YYYY-MM-DD date format."

