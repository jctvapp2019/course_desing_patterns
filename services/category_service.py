from services.exceptions import ConflictError, NotFoundError, ValidationError


class CategoryService:
    def __init__(self, categories):
        self._categories = categories

    def list_categories(self):
        return self._categories.find_all()

    def get_category(self, category_id):
        category = self._categories.find_by_id(category_id)
        if category is None:
            raise NotFoundError('Category not found')
        return category

    def create_category(self, name):
        name = _required(name, 'Category name is required')
        if self._categories.find_by_name(name):
            raise ConflictError('Category already exists')
        return self._categories.add({'name': name})

    def delete_category(self, name):
        name = _required(name, 'Category name is required')
        if not self._categories.remove_by_name(name):
            raise NotFoundError('Category not found')


def _required(value, message):
    value = (value or '').strip()
    if not value:
        raise ValidationError(message)
    return value
