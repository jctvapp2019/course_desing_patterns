"""Adaptador temporal sobre JsonDatabase.

Mantiene la interfaz que usan los endpoints mientras se introducen los
repositorios (commit 4), momento en el que este módulo se elimina.
"""
from data.json_database import JsonDatabase


class DatabaseConnection:
    def __init__(self, json_file_path):
        self._db = JsonDatabase(json_file_path)

    def connect(self):
        """Se conserva por compatibilidad: la carga la hace JsonDatabase una sola vez."""

    def get_products(self):
        return self._db.get_collection("products")

    def add_product(self, new_product):
        self._append("products", new_product)

    def get_categories(self):
        return self._db.get_collection("categories")

    def add_category(self, new_category):
        self._append("categories", new_category)

    def remove_category(self, category_name):
        categories = [c for c in self.get_categories() if c["name"] != category_name]
        self._db.save_collection("categories", categories)

    def get_favorites(self):
        return self._db.get_collection("favorites")

    def add_favorite(self, new_favorite):
        self._append("favorites", new_favorite)

    def save_favorites(self, favorites):
        self._db.save_collection("favorites", favorites)

    def _append(self, collection, item):
        items = self._db.get_collection(collection)
        items.append(item)
        self._db.save_collection(collection, items)
