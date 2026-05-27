from app.models.schemas import FieldType, FormField
from app.services.validation_service import ValidationService


def test_validation_rejects_bad_ifsc():
    fields = [FormField(id="ifsc", label="IFSC", type=FieldType.ifsc, required=True)]
    result = ValidationService().validate(fields, {"ifsc": "BAD"})
    assert result.valid is False
    assert result.issues[0].field_id == "ifsc"


def test_validation_accepts_repeated_required_value():
    fields = [FormField(id="phone", label="Mobile", type=FieldType.phone, required=True)]
    result = ValidationService().validate(fields, {"phone": "9876543210"})
    assert result.valid is True
    assert result.normalized_answers["phone"] == "9876543210"

