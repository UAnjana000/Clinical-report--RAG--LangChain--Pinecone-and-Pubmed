"""Typed errors for the AI layer external integrations."""


class AIServiceError(Exception):
    """Base error for AI layer external service failures."""


class OllamaUnreachableError(AIServiceError):
    """Ollama could not be reached or returned an unrecoverable error."""


class OllamaResponseError(AIServiceError):
    """Ollama responded but the payload could not be parsed/validated."""


class PineconeUnavailableError(AIServiceError):
    """Pinecone is not configured or could not be reached."""


class PubMedFetchError(AIServiceError):
    """NCBI E-utilities request failed."""
