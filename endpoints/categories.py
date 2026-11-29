import config
from flask_restful import Resource, reqparse

from auth.decorators import token_required
from auth.strategies import default_auth_strategy
from data.json_database import JsonDatabase
from endpoints.errors import handle_service_errors
from repositories.category_repository import CategoryRepository
from services.category_service import CategoryService


class CategoriesResource(Resource):
    method_decorators = [handle_service_errors]

    def __init__(self):
        database = JsonDatabase(config.DATABASE_PATH)
        self.service = CategoryService(CategoryRepository(database))
        self.auth_strategy = default_auth_strategy()

    @token_required
    def get(self, category_id=None):
        if category_id is not None:
            return self.service.get_category(category_id)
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
