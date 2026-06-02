from app.services.pronunciation.providers import PronunciationProvider


class MockPronunciationProvider(PronunciationProvider):
    def score(self, audio_path: str, reference_text: str) -> dict:
        del audio_path

        words = [
            {
                "word": word,
                "accuracy": 85.0,
                "error_type": "None",
            }
            for word in reference_text.split()
        ]

        return {
            "reference_text": reference_text,
            "recognized_text": reference_text,
            "scores": {
                "pronunciation": 85.0,
                "accuracy": 86.0,
                "fluency": 80.0,
                "completeness": 90.0,
                "prosody": None,
            },
            "words": words,
        }
