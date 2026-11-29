import config
from flask import Blueprint, request
from flask_restful import Resource, Api

class AuthenticationResource(Resource):
    def post(self):
        username = request.json.get('username')
        password = request.json.get('password')

        if username == config.AUTH_USERNAME and password == config.AUTH_PASSWORD:
            return {'token': config.AUTH_TOKEN}, 200
        else:
            return {'message': 'unauthorized'}, 401



