from app.services.stt.providers import STTProvider

MOCK_TRANSCRIPT = "I want practice English."


class MockSTTProvider(STTProvider):
    def transcribe(self, audio_path: str) -> str:
        del audio_path
        return MOCK_TRANSCRIPT
