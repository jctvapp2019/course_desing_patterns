from flask_restful import reqparse

from auth.decorators import token_required
from endpoints.base import ServiceResource


class FavoritesResource(ServiceResource):
    """Colección: /favorites"""

    @token_required
    def get(self):
        return self.service.list_favorites(), 200

    @token_required
    def post(self):
        args = self._parse_favorite()
        new_favorite = self.service.add_favorite(args['user_id'], args['product_id'])
        return {'message': 'Product added to favorites', 'favorite': new_favorite}, 201

    @token_required
    def delete(self):
        args = self._parse_favorite()
        self.service.remove_favorite(args['user_id'], args['product_id'])
        return {'message': 'Product removed from favorites'}, 200

    @staticmethod
    def _parse_favorite():
        parser = reqparse.RequestParser()
        parser.add_argument('user_id', type=int, required=True, help='User ID')
        parser.add_argument('product_id', type=int, required=True, help='Product ID')
        return parser.parse_args()
