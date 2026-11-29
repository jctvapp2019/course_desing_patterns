"""Decorador que protege los métodos de un recurso con autenticación por token."""
from functools import wraps

from flask import request


def token_required(method):
    """Valida el header Authorization con la estrategia del recurso antes de ejecutar el método."""

    @wraps(method)
    def wrapper(resource, *args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return {'message': 'Unauthorized access token not found'}, 401
        if not resource.auth_strategy.is_valid(token):
            return {'message': 'Unauthorized invalid token'}, 401
        return method(resource, *args, **kwargs)

    return wrapper
