import config
from flask_restful import Resource, reqparse
import json
from flask import request
from data.json_database import JsonDatabase
from repositories.product_repository import ProductRepository

def is_valid_token(token):
    return token == config.AUTH_TOKEN

class ProductsResource(Resource):
    def __init__(self):
        self.products = ProductRepository(JsonDatabase(config.DATABASE_PATH))
        self.parser = reqparse.RequestParser()
        
    def get(self, product_id=None):
        args = self.parser.parse_args()
        token = request.headers.get('Authorization')
        category_filter = request.args.get('category')
      
        if not token:
            return { 'message': 'Unauthorized acces token not found'}, 401

        if not is_valid_token(token):
           return { 'message': 'Unauthorized invalid token'}, 401

        if category_filter:
            return self.products.find_by_category(category_filter)
        
        if product_id is not None:
            product = self.products.find_by_id(product_id)
            if product is not None:
                return product
            else:
                return {'message': 'Product not found'}, 404
              
        return self.products.find_all()

    def post(self):
        token = request.headers.get('Authorization')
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


