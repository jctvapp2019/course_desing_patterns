from flask import Flask
from flask_restful import Api

import config
from auth.strategies import StaticTokenAuthStrategy
from data.json_database import JsonDatabase
from endpoints.auth import AuthenticationResource
from endpoints.categories import CategoriesResource, CategoryResource
from endpoints.favorites import FavoritesResource
from endpoints.products import ProductResource, ProductsResource
from repositories.category_repository import CategoryRepository
from repositories.favorite_repository import FavoriteRepository
from repositories.product_repository import ProductRepository
from services.category_service import CategoryService
from services.favorite_service import FavoriteService
from services.product_service import ProductService


def create_app(database_path=None, auth_strategy=None):
    """Construye la aplicación y conecta sus dependencias (patrón Factory).

    Es el único lugar que conoce las implementaciones concretas. Los recursos
    reciben sus dependencias ya construidas (inyección de dependencias).
    """
    app = Flask(__name__)
    api = Api(app)

    database = JsonDatabase(database_path or config.DATABASE_PATH)
    auth_strategy = auth_strategy or StaticTokenAuthStrategy(
        config.AUTH_USERNAME, config.AUTH_PASSWORD, config.AUTH_TOKEN
    )

    products = ProductRepository(database)
    categories = CategoryRepository(database)
    favorites = FavoriteRepository(database)

    def dependencies(service=None):
        kwargs = {'auth_strategy': auth_strategy}
        if service is not None:
            kwargs['service'] = service
        return kwargs

    api.add_resource(AuthenticationResource, '/auth',
                     resource_class_kwargs=dependencies())
    product_deps = dependencies(ProductService(products, categories))
    category_deps = dependencies(CategoryService(categories))

    # Colección y elemento en recursos separados: un método no soportado en una
    # ruta responde 405 en lugar de fallar con 500 (A8).
    api.add_resource(ProductsResource, '/products', resource_class_kwargs=product_deps)
    api.add_resource(ProductResource, '/products/<int:product_id>',
                     resource_class_kwargs=product_deps)
    api.add_resource(CategoriesResource, '/categories', resource_class_kwargs=category_deps)
    api.add_resource(CategoryResource, '/categories/<int:category_id>',
                     resource_class_kwargs=category_deps)
    api.add_resource(FavoritesResource, '/favorites',
                     resource_class_kwargs=dependencies(FavoriteService(favorites, products)))

    return app


if __name__ == '__main__':
    create_app().run(debug=True)
