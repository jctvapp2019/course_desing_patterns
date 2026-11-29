"""Excepciones de dominio. No conocen HTTP: la traducción ocurre en endpoints/errors.py."""


class ServiceError(Exception):
    def __init__(self, message):
        super().__init__(message)
        self.message = message


class ValidationError(ServiceError):
    """Los datos recibidos no cumplen una regla de negocio."""


class NotFoundError(ServiceError):
    """El recurso solicitado no existe."""


class ConflictError(ServiceError):
    """La operación entra en conflicto con el estado actual (por ejemplo, un duplicado)."""
