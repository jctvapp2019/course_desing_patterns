import config
from flask_restful import Resource, reqparse
import json
from flask import request
from data.json_database import JsonDatabase
from repositories.favorite_repository import FavoriteRepository
from auth.decorators import token_required
from auth.strategies import default_auth_strategy

class FavoritesResource(Resource):
    def __init__(self):
        self.favorites = FavoriteRepository(JsonDatabase(config.DATABASE_PATH))
        self.auth_strategy = default_auth_strategy()

    @token_required
    def get(self):
        return self.favorites.find_all(), 200

    @token_required
    def post(self):
        parser = reqparse.RequestParser()
        parser.add_argument('user_id', type=int, required=True, help='User ID')
        parser.add_argument('product_id', type=int, required=True, help='Product ID')
        args = parser.parse_args()
        new_favorite = {
            'user_id': args['user_id'],
            'product_id': args['product_id']
        }

        self.favorites.add(new_favorite)
        return {'message': 'Product added to favorites', 'favorite': new_favorite}, 201

    @token_required
    def delete(self):
        parser = reqparse.RequestParser()
        parser.add_argument('user_id', type=int, required=True, help='User ID')
        parser.add_argument('product_id', type=int, required=True, help='Product ID')

        args = parser.parse_args()
        user_id = args['user_id']
        product_id = args['product_id']

        # Encuentra y elimina el producto de favoritos
        self.favorites.remove(user_id, product_id)

        return {'message': 'Product removed from favorites'}, 200
