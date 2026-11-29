import config
from flask import request
from flask_restful import Resource, reqparse

from auth.decorators import token_required
from auth.strategies import default_auth_strategy
from data.json_database import JsonDatabase
from endpoints.errors import handle_service_errors
from repositories.category_repository import CategoryRepository
from repositories.product_repository import ProductRepository
from services.product_service import ProductService


class ProductsResource(Resource):
    method_decorators = [handle_service_errors]

    def __init__(self):
        database = JsonDatabase(config.DATABASE_PATH)
        self.service = ProductService(ProductRepository(database), CategoryRepository(database))
        self.auth_strategy = default_auth_strategy()

    @token_required
    def get(self, product_id=None):
        if product_id is not None:
            return self.service.get_product(product_id)
        return self.service.list_products(request.args.get('category'))

    @token_required
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('name', type=str, required=True, help='Name of the product')
        parser.add_argument('category', type=str, required=True, help='Category of the product')
        parser.add_argument('price', type=float, required=True, help='Price of the product')
        args = parser.parse_args()
        new_product = self.service.create_product(args['name'], args['category'], args['price'])
        return {'mensaje': 'Product added', 'product': new_product}, 201
