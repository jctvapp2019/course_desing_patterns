from flask import request
from flask_restful import reqparse

from auth.decorators import token_required
from endpoints.base import ServiceResource


class ProductsResource(ServiceResource):
    """Colección: /products"""

    @token_required
    def get(self):
        return self.service.list_products(request.args.get('category'))

    @token_required
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('name', type=str, required=True, help='Name of the product')
        parser.add_argument('category', type=str, required=True, help='Category of the product')
        parser.add_argument('price', type=float, required=True, help='Price of the product')
        args = parser.parse_args()
        new_product = self.service.create_product(args['name'], args['category'], args['price'])
        return {'message': 'Product added', 'product': new_product}, 201


class ProductResource(ServiceResource):
    """Elemento: /products/<id>"""

    @token_required
    def get(self, product_id):
        return self.service.get_product(product_id)
