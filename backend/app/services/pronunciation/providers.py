from abc import ABC, abstractmethod


class PronunciationProvider(ABC):
    @abstractmethod
    def score(self, audio_path: str, reference_text: str) -> dict:
        raise NotImplementedError
