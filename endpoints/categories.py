import config
from flask import Flask, request
from flask_restful import Resource, Api, reqparse
import json
from data.json_database import JsonDatabase
from repositories.category_repository import CategoryRepository
from auth.decorators import token_required
from auth.strategies import default_auth_strategy

class CategoriesResource(Resource):
    def __init__(self):
        self.categories = CategoryRepository(JsonDatabase(config.DATABASE_PATH))
        self.parser = reqparse.RequestParser()
        self.auth_strategy = default_auth_strategy()

    @token_required
    def get(self, category_id=None):
        if category_id is not None:
            category = self.categories.find_by_id(category_id)
            if category is not None:
                return category
            else:
                return {'message': 'Category not found'}, 404
         
        return self.categories.find_all()

    @token_required
    def post(self):
        self.parser.add_argument('name', type=str, required=True, help='Name of the category')
 
        args = self.parser.parse_args()
        print("*****",args)
        new_category_name = args['name']
        if not new_category_name:
            return {'message': 'Category name is required'}, 400

        if self.categories.find_by_name(new_category_name):
            return {'message': 'Category already exists'}, 400

        self.categories.add({'name': new_category_name})

        return {'message': 'Category added successfully'}, 201

    @token_required
    def delete(self):
        args = self.parser.parse_args()
        self.parser.add_argument('name', type=str, required=True, help='Name of the category')
        args = self.parser.parse_args()
        category_name = args['name']
 
        if not category_name:
            return {'message': 'Category name is required'}, 400

        if not self.categories.remove_by_name(category_name):
            return {'message': 'Category not found'}, 404

        return {'message': 'Category removed successfully'}, 200

