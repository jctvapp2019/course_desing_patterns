"""Repositorios base sobre las colecciones de JsonDatabase."""


class BaseRepository:
    """Flujo común de acceso a una colección (patrón Template Method).

    `add` y `remove_where` fijan los pasos: leer, modificar y persistir de
    forma atómica. Las subclases personalizan el paso `_prepare_new`.
    """

    collection_name = None

    def __init__(self, database):
        self._db = database

    def find_all(self):
        return self._db.get_collection(self.collection_name)

    def add(self, item):
        def append(items):
            new_item = self._prepare_new(dict(item), items)
            items.append(new_item)
            return new_item

        return self._db.update_collection(self.collection_name, append)

    def remove_where(self, predicate):
        """Elimina los elementos que cumplen el predicado y devuelve cuántos eliminó."""
        def remove(items):
            remaining = [item for item in items if not predicate(item)]
            removed = len(items) - len(remaining)
            items[:] = remaining
            return removed

        return self._db.update_collection(self.collection_name, remove)

    def _prepare_new(self, item, existing_items):
        """Paso del template que las subclases pueden sobrescribir."""
        return item


class IdentifiedRepository(BaseRepository):
    """Repositorio para entidades con `id` numérico autoincremental."""

    def find_by_id(self, entity_id):
        return next((item for item in self.find_all() if item["id"] == entity_id), None)

    def _prepare_new(self, item, existing_items):
        next_id = max((existing["id"] for existing in existing_items), default=0) + 1
        return {"id": next_id, **item}
