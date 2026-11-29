from services.exceptions import ConflictError, NotFoundError


class FavoriteService:
    def __init__(self, favorites, products):
        self._favorites = favorites
        self._products = products

    def list_favorites(self):
        return self._favorites.find_all()

    def add_favorite(self, user_id, product_id):
        if self._products.find_by_id(product_id) is None:
            raise NotFoundError('Product not found')
        if self._favorites.find(user_id, product_id) is not None:
            raise ConflictError('Product already in favorites')
        return self._favorites.add({'user_id': user_id, 'product_id': product_id})

    def remove_favorite(self, user_id, product_id):
        self._favorites.remove(user_id, product_id)
