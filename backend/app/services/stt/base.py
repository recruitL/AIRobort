class STTServiceError(Exception):
    pass


class STTConfigurationError(STTServiceError):
    pass


class STTTranscriptionError(STTServiceError):
    pass


class STTEmptyTranscriptError(STTServiceError):
    pass
