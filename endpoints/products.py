import config
from flask_restful import Resource, reqparse
import json
from flask import request
from data.json_database import JsonDatabase
from repositories.product_repository import ProductRepository
from auth.decorators import token_required
from auth.strategies import default_auth_strategy

class ProductsResource(Resource):
    def __init__(self):
        self.products = ProductRepository(JsonDatabase(config.DATABASE_PATH))
        self.parser = reqparse.RequestParser()
        self.auth_strategy = default_auth_strategy()

    @token_required
    def get(self, product_id=None):
        args = self.parser.parse_args()
        category_filter = request.args.get('category')

        if category_filter:
            return self.products.find_by_category(category_filter)
        
        if product_id is not None:
            product = self.products.find_by_id(product_id)
            if product is not None:
                return product
            else:
                return {'message': 'Product not found'}, 404
              
        return self.products.find_all()

    @token_required
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('name', type=str, required=True, help='Name of the product')
        parser.add_argument('category', type=str, required=True, help='Category of the product')
        parser.add_argument('price', type=float, required=True, help='Price of the product')

        args = parser.parse_args()
        new_product = self.products.add({
            'name': args['name'],
            'category': args['category'],
            'price': args['price']
        })
        return {'mensaje': 'Product added', 'product': new_product}, 201


