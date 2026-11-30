# API de tienda: refactorización con patrones de diseño

> **Enunciado original:** *"The following is a simple implementation of a REST API with poor
> coding practices and no software design. Try to improve this code by applying everything
> you've learned about software design patterns, clean code, and SOLID principles."*
>
> Este proyecto **ya fue refactorizado**. El análisis de problemas, los patrones aplicados,
> las decisiones de diseño y los diagramas están en [`REFLECTION.md`](REFLECTION.md).

API REST en Flask para gestionar productos, categorías y favoritos, con autenticación por
token y un archivo JSON (`db.json`) como base de datos.

## Cómo ejecutar

1. **Instalar Python** 3.10 o superior desde [python.org](https://www.python.org/downloads/)
   y agregarlo a las variables de entorno. Se verificó con Python 3.13.5.
2. **Abrir Git Bash** (recomendado) y clonar el repositorio o descomprimir la carpeta:
   ```bash
   cd course_desing_patterns
   ```
3. **Crear el entorno virtual:**
   ```bash
   python -m venv venv
   ```
4. **Activar el entorno virtual:**
   ```bash
   source venv/Scripts/activate   # Windows (Git Bash)
   source venv/bin/activate       # Linux / macOS
   ```
5. **Instalar las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```
6. **Ejecutar la aplicación:**
   ```bash
   python app.py
   ```
7. **Probar los endpoints** en `http://127.0.0.1:5000` con
   [Insomnia](https://insomnia.rest/download) o Postman.

### Configuración opcional

Los valores por defecto están en `config.py` y se pueden sobrescribir con variables de entorno:

| Variable | Valor por defecto | Descripción |
|---|---|---|
| `DATABASE_PATH` | `db.json` (en la raíz del proyecto) | Archivo JSON usado como base de datos |
| `AUTH_USERNAME` | `student` | Usuario aceptado por `/auth` |
| `AUTH_PASSWORD` | `desingp` | Contraseña aceptada por `/auth` |
| `AUTH_TOKEN` | `abcd1234` | Token que entrega `/auth` y que exigen los demás endpoints |

## Endpoints

Todos los endpoints, excepto `/auth`, exigen el header `Authorization: <token>`, con el
token tal cual lo entrega `/auth` (sin el prefijo `Bearer`).

### Autenticación

| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| POST | `/auth` | `{"username": "student", "password": "desingp"}` | `200 {"token": "abcd1234"}` · `401` si las credenciales son inválidas |

### Productos

| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| GET | `/products` | — | `200` lista de productos |
| GET | `/products?category=men` | — | `200` productos de la categoría (sin distinguir mayúsculas) |
| GET | `/products/<id>` | — | `200` producto · `404` si no existe |
| POST | `/products` | `{"name": "Cap", "category": "men", "price": 9.5}` | `201 {"message", "product"}` · `400` si falta un campo, el precio es negativo o la categoría no existe |

### Categorías

| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| GET | `/categories` | — | `200` lista de categorías |
| GET | `/categories/<id>` | — | `200` categoría · `404` si no existe |
| POST | `/categories` | `{"name": "babies"}` | `201` · `400` si el nombre está vacío o ya existe |
| DELETE | `/categories` | `{"name": "babies"}` | `200` · `404` si no existe |

### Favoritos

| Método | Ruta | Cuerpo | Respuesta |
|---|---|---|---|
| GET | `/favorites` | — | `200` lista de favoritos |
| POST | `/favorites` | `{"user_id": 1, "product_id": 2}` | `201 {"message", "favorite"}` · `404` si el producto no existe · `400` si ya está en favoritos |
| DELETE | `/favorites` | `{"user_id": 1, "product_id": 2}` | `200` |

### Errores comunes

| Código | Causa |
|---|---|
| `400` | Datos inválidos o regla de negocio incumplida. El cuerpo trae `{"message": ...}` |
| `401` | Token ausente o inválido, o credenciales incorrectas en `/auth` |
| `404` | El recurso no existe |
| `405` | Método no soportado en la ruta (por ejemplo, `POST /products/1`) |

## Arquitectura

```
app.py                  create_app(): arma la aplicación e inyecta dependencias   (Factory)
config.py               configuración centralizada con variables de entorno
auth/
  strategies.py         AuthStrategy / StaticTokenAuthStrategy                    (Strategy)
  decorators.py         @token_required                                           (Decorator)
endpoints/              recursos HTTP de Flask-RESTful (colección y elemento por entidad)
  base.py               ServiceResource: constructor con inyección y manejo de errores
  errors.py             traduce las excepciones de dominio a códigos HTTP         (Decorator)
services/               reglas de negocio de cada entidad                         (Facade)
repositories/           BaseRepository y un repositorio por entidad               (Repository + Template Method)
data/
  json_database.py      acceso único al archivo JSON                              (Singleton)
db.json                 base de datos
db_bck.json             respaldo de los datos originales
```

El detalle de cada patrón, los problemas que resuelve y los diagramas antes y después
están en [`REFLECTION.md`](REFLECTION.md).
