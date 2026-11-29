"""Configuración centralizada de la aplicación.

Los valores se pueden sobrescribir con variables de entorno.
"""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATABASE_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "db.json"))

AUTH_USERNAME = os.environ.get("AUTH_USERNAME", "student")
AUTH_PASSWORD = os.environ.get("AUTH_PASSWORD", "desingp")
AUTH_TOKEN = os.environ.get("AUTH_TOKEN", "abcd1234")
