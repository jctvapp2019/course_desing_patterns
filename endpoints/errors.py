"""Traduce las excepciones de la capa de servicios a respuestas HTTP."""
from functools import wraps

from services.exceptions import ConflictError, NotFoundError, ServiceError, ValidationError

STATUS_CODES = {
    ValidationError: 400,
    NotFoundError: 404,
    ConflictError: 400,   # se conserva el 400 que devolvía el original para duplicados
}


def handle_service_errors(method):
    @wraps(method)
    def wrapper(*args, **kwargs):
        try:
            return method(*args, **kwargs)
        except ServiceError as error:
            return {'message': error.message}, STATUS_CODES.get(type(error), 400)

    return wrapper
