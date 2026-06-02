class TTSServiceError(Exception):
    pass


class TTSConfigurationError(TTSServiceError):
    pass


class TTSSynthesisError(TTSServiceError):
    pass
