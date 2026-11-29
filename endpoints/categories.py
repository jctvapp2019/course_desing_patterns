from flask_restful import Resource, reqparse

from auth.decorators import token_required
from endpoints.errors import handle_service_errors


class CategoriesResource(Resource):
    method_decorators = [handle_service_errors]

    def __init__(self, service, auth_strategy):
        self.service = service
        self.auth_strategy = auth_strategy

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
