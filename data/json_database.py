"""Acceso al archivo JSON que actúa como base de datos."""
import json
import os
import threading
from copy import deepcopy


class DatabaseError(Exception):
    """Error al leer o escribir la base de datos JSON."""


class JsonDatabase:
    """Única instancia de acceso al archivo JSON (patrón Singleton).

    Carga el archivo una sola vez, mantiene los datos en memoria y
    serializa las escrituras con un lock para evitar condiciones de carrera.
    """

    _instance = None
    _instance_lock = threading.Lock()

    def __new__(cls, file_path):
        with cls._instance_lock:
            if cls._instance is None:
                instance = super().__new__(cls)
                instance._file_path = file_path
                instance._lock = threading.RLock()
                instance._data = instance._load()
                cls._instance = instance
            elif cls._instance._file_path != file_path:
                raise DatabaseError(
                    f"JsonDatabase ya está inicializada con '{cls._instance._file_path}'"
                )
        return cls._instance

    def get_collection(self, name):
        """Devuelve una copia de la colección para que nadie modifique el estado interno."""
        with self._lock:
            return deepcopy(self._data.get(name, []))

    def save_collection(self, name, items):
        """Reemplaza la colección y la persiste en disco."""
        with self._lock:
            self._data[name] = deepcopy(items)
            self._write()

    def update_collection(self, name, update):
        """Lee, transforma y persiste una colección como una sola operación.

        `update` recibe una copia de la colección, la modifica en sitio y
        puede devolver un resultado que se retorna al llamador.
        """
        with self._lock:
            items = deepcopy(self._data.get(name, []))
            result = update(items)
            self._data[name] = items
            self._write()
            return result

    def _load(self):
        try:
            with open(self._file_path, "r", encoding="utf-8") as json_file:
                return json.load(json_file)
        except FileNotFoundError as error:
            raise DatabaseError(f"No se encontró el archivo '{self._file_path}'") from error
        except json.JSONDecodeError as error:
            raise DatabaseError(f"El archivo '{self._file_path}' no es un JSON válido") from error

    def _write(self):
        temp_path = f"{self._file_path}.tmp"
        with open(temp_path, "w", encoding="utf-8") as json_file:
            json.dump(self._data, json_file, indent=4)
        os.replace(temp_path, self._file_path)
