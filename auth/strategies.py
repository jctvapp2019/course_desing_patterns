"""Estrategias de autenticación (patrón Strategy).

Los recursos dependen de la interfaz AuthStrategy y no de una implementación
concreta, por lo que se puede cambiar el mecanismo (por ejemplo, a JWT) sin
modificar los endpoints.
"""
import hmac
from abc import ABC, abstractmethod

import config


class AuthStrategy(ABC):
    @abstractmethod
    def issue_token(self, username, password):
        """Devuelve un token si las credenciales son válidas, o None."""

    @abstractmethod
    def is_valid(self, token):
        """Indica si el token recibido es válido."""


class StaticTokenAuthStrategy(AuthStrategy):
    """Credenciales y token fijos, tomados de la configuración."""

    def __init__(self, username, password, token):
        self._username = username
        self._password = password
        self._token = token

    def issue_token(self, username, password):
        if _safe_equals(username, self._username) and _safe_equals(password, self._password):
            return self._token
        return None

    def is_valid(self, token):
        return _safe_equals(token, self._token)


def default_auth_strategy():
    """Estrategia por defecto. En el commit 7 pasará a inyectarse desde create_app."""
    return StaticTokenAuthStrategy(config.AUTH_USERNAME, config.AUTH_PASSWORD, config.AUTH_TOKEN)


def _safe_equals(received, expected):
    """Comparación en tiempo constante, para evitar ataques de temporización."""
    return isinstance(received, str) and hmac.compare_digest(received, expected)
