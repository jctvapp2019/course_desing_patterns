from repositories.base_repository import IdentifiedRepository


class CategoryRepository(IdentifiedRepository):
    collection_name = "categories"

    def find_by_name(self, name):
        name = name.lower()
        return next((c for c in self.find_all() if c["name"].lower() == name), None)

    def remove_by_name(self, name):
        name = name.lower()
        return self.remove_where(lambda c: c["name"].lower() == name) > 0
