from flask import request
from flask_restful import Resource

class AuthenticationResource(Resource):
    def __init__(self, auth_strategy):
        self.auth_strategy = auth_strategy

    def post(self):
        body = request.get_json(silent=True) or {}
        token = self.auth_strategy.issue_token(body.get('username'), body.get('password'))
        if token is None:
            return {'message': 'unauthorized'}, 401
        return {'token': token}, 200



