from flask_restful import Resource

from endpoints.errors import handle_service_errors


class ServiceResource(Resource):
    """Base de los recursos que delegan en un servicio y requieren autenticación."""

    method_decorators = [handle_service_errors]

    def __init__(self, service, auth_strategy):
        self.service = service
        self.auth_strategy = auth_strategy
