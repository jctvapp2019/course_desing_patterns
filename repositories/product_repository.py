from repositories.base_repository import IdentifiedRepository


class ProductRepository(IdentifiedRepository):
    collection_name = "products"

    def find_by_category(self, category):
        category = category.lower()
        return [p for p in self.find_all() if p["category"].lower() == category]
