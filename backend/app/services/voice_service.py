import asyncio
import tempfile
from pathlib import Path

from faster_whisper import WhisperModel

from app.core.config import Settings


class VoiceService:
    _models: dict[str, object] = {}

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def transcribe(self, audio_bytes: bytes, filename: str) -> str:
        suffix = Path(filename).suffix or ".webm"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(audio_bytes)
            tmp_path = Path(tmp.name)

        try:
            return await asyncio.to_thread(self._transcribe_file, tmp_path)
        finally:
            tmp_path.unlink(missing_ok=True)

    def _transcribe_file(self, path: Path) -> str:
        model = self._load_model(self.settings.whisper_model)
        segments, _info = model.transcribe(str(path), beam_size=1)
        return " ".join(segment.text.strip() for segment in segments).strip()

    @classmethod
    def _load_model(cls, model_name: str):
        if model_name not in cls._models:
            cls._models[model_name] = WhisperModel(model_name, device="cpu", compute_type="int8")
        return cls._models[model_name]
