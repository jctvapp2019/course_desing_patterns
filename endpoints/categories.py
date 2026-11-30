from flask_restful import reqparse

from auth.decorators import token_required
from endpoints.base import ServiceResource


class CategoriesResource(ServiceResource):
    """Colección: /categories"""

    @token_required
    def get(self):
        return self.service.list_categories()

    @token_required
    def post(self):
        self.service.create_category(self._parse_name())
        return {'message': 'Category added successfully'}, 201

    @token_required
    def delete(self):
        self.service.delete_category(self._parse_name())
        return {'message': 'Category removed successfully'}, 200

    @staticmethod
    def _parse_name():
        parser = reqparse.RequestParser()
        parser.add_argument('name', type=str, required=True, help='Name of the category')
        return parser.parse_args()['name']


class CategoryResource(ServiceResource):
    """Elemento: /categories/<id>"""

    @token_required
    def get(self, category_id):
        return self.service.get_category(category_id)
