from services.exceptions import NotFoundError, ValidationError


class ProductService:
    def __init__(self, products, categories):
        self._products = products
        self._categories = categories

    def list_products(self, category=None):
        if category:
            return self._products.find_by_category(category)
        return self._products.find_all()

    def get_product(self, product_id):
        product = self._products.find_by_id(product_id)
        if product is None:
            raise NotFoundError('Product not found')
        return product

    def create_product(self, name, category, price):
        name = (name or '').strip()
        if not name:
            raise ValidationError('Product name is required')
        if price < 0:
            raise ValidationError('Price must be greater than or equal to 0')
        existing_category = self._categories.find_by_name(category or '')
        if existing_category is None:
            raise ValidationError(f"Category '{category}' does not exist")
        return self._products.add({
            'name': name,
            'category': existing_category['name'],
            'price': price
        })
