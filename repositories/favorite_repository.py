from repositories.base_repository import BaseRepository


class FavoriteRepository(BaseRepository):
    collection_name = "favorites"

    def find(self, user_id, product_id):
        return next((f for f in self.find_all()
                     if f["user_id"] == user_id and f["product_id"] == product_id), None)

    def remove(self, user_id, product_id):
        return self.remove_where(
            lambda f: f["user_id"] == user_id and f["product_id"] == product_id
        ) > 0
