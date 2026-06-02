import json
from pathlib import Path

import azure.cognitiveservices.speech as speechsdk

from app.config import get_settings
from app.services.pronunciation.audio import prepare_audio_for_assessment
from app.services.pronunciation.base import (
    AzureAssessmentError,
    AzureCredentialsError,
)
from app.services.pronunciation.providers import PronunciationProvider


def _ensure_azure_credentials() -> tuple[str, str]:
    settings = get_settings()
    if not settings.azure_speech_key or not settings.azure_speech_region:
        raise AzureCredentialsError(
            "Azure Speech credentials are not configured. "
            "Set AZURE_SPEECH_KEY and AZURE_SPEECH_REGION in .env."
        )
    return settings.azure_speech_key, settings.azure_speech_region


def _parse_word_feedback(result: speechsdk.SpeechRecognitionResult) -> list[dict]:
    raw_json = result.properties.get(
        speechsdk.PropertyId.SpeechServiceResponse_JsonResult
    )
    if not raw_json:
        return []

    payload = json.loads(raw_json)
    nbest = payload.get("NBest") or []
    if not nbest:
        return []

    words: list[dict] = []
    for item in nbest[0].get("Words", []):
        assessment = item.get("PronunciationAssessment") or {}
        words.append(
            {
                "word": item.get("Word", ""),
                "accuracy": float(assessment.get("AccuracyScore", 0.0)),
                "error_type": assessment.get("ErrorType") or "None",
            }
        )
    return words


def _extract_prosody(result: speechsdk.SpeechRecognitionResult) -> float | None:
    raw_json = result.properties.get(
        speechsdk.PropertyId.SpeechServiceResponse_JsonResult
    )
    if not raw_json:
        return None

    payload = json.loads(raw_json)
    nbest = payload.get("NBest") or []
    if not nbest:
        return None

    assessment = nbest[0].get("PronunciationAssessment") or {}
    prosody = assessment.get("ProsodyScore")
    if prosody is None:
        return None
    return float(prosody)


def _run_azure_assessment(
    audio_path: str,
    reference_text: str,
    speech_key: str,
    speech_region: str,
) -> tuple[speechsdk.SpeechRecognitionResult, speechsdk.PronunciationAssessmentResult]:
    speech_config = speechsdk.SpeechConfig(subscription=speech_key, region=speech_region)
    speech_config.speech_recognition_language = "en-US"
    audio_config = speechsdk.audio.AudioConfig(filename=audio_path)

    pronunciation_config = speechsdk.PronunciationAssessmentConfig(
        reference_text=reference_text,
        grading_system=speechsdk.PronunciationAssessmentGradingSystem.HundredMark,
        granularity=speechsdk.PronunciationAssessmentGranularity.Word,
        enable_miscue=True,
    )

    recognizer = speechsdk.SpeechRecognizer(
        speech_config=speech_config,
        audio_config=audio_config,
    )
    pronunciation_config.apply_to(recognizer)

    result = recognizer.recognize_once()
    if result.reason != speechsdk.ResultReason.RecognizedSpeech:
        details = result.cancellation_details
        if details and details.reason == speechsdk.CancellationReason.Error:
            raise AzureAssessmentError(
                details.error_details or "Azure Speech recognition failed."
            )
        raise AzureAssessmentError(
            f"Azure Speech could not recognize the audio. Reason: {result.reason.name}"
        )

    assessment = speechsdk.PronunciationAssessmentResult(result)
    return result, assessment


class AzurePronunciationProvider(PronunciationProvider):
    def score(self, audio_path: str, reference_text: str) -> dict:
        speech_key, speech_region = _ensure_azure_credentials()

        source_path = Path(audio_path)
        assessment_path, converted = prepare_audio_for_assessment(source_path)
        converted_path = assessment_path if converted else None

        try:
            result, assessment = _run_azure_assessment(
                str(assessment_path),
                reference_text,
                speech_key,
                speech_region,
            )
            words = _parse_word_feedback(result)

            return {
                "reference_text": reference_text,
                "recognized_text": result.text or "",
                "scores": {
                    "pronunciation": float(assessment.pronunciation_score),
                    "accuracy": float(assessment.accuracy_score),
                    "fluency": float(assessment.fluency_score),
                    "completeness": float(assessment.completeness_score),
                    "prosody": _extract_prosody(result),
                },
                "words": words,
            }
        finally:
            if converted_path is not None:
                converted_path.unlink(missing_ok=True)
