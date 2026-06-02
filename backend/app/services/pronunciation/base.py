class PronunciationServiceError(Exception):
    pass


class PronunciationConfigurationError(PronunciationServiceError):
    pass


class AzureCredentialsError(PronunciationServiceError):
    pass


class FFmpegNotFoundError(PronunciationServiceError):
    pass


class FFmpegConversionError(PronunciationServiceError):
    pass


class AzureAssessmentError(PronunciationServiceError):
    pass
