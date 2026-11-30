# Refactorización con patrones de diseño — REFLECTION

> **Autor:** Julio César Torres Valderrama
> **Programa:** Especialización en Ingeniería de Software
> **Materia:** Patrones de Diseño
> **Actividad:** Actividad evaluativa 2 — Universidad Tecnológica de Bolívar
>
> Proyecto base: API REST en Flask con malas prácticas intencionales.

## 1. Contexto y análisis inicial

La API expone los recursos `/auth`, `/products`, `/categories` y `/favorites`,
y usa archivos JSON como base de datos (`db.json`).

**Ejecución del proyecto original**

- Entorno: Python 3.13.5, Flask 3.1.3, Flask-RESTful 0.3.10, Windows con Git Bash.
- En Windows el entorno virtual se activa con `source venv/Scripts/activate`
  (el README original indica `venv/bin/activate`, que corresponde a Linux/macOS).
- Los endpoints GET responden correctamente usando el header `Authorization: abcd1234`.

## 2. Problemas identificados

### 2.1 Errores funcionales (comprobados ejecutando la API)

| # | Ubicación | Problema | Evidencia |
|---|---|---|---|
| A1 | `endpoints/auth.py:10` y `is_valid_token` en los 3 endpoints | El login entrega `abcd12345` pero los endpoints validan `abcd1234` | Con el token del login se responde `401 Unauthorized invalid token` |
| A2 | `endpoints/products.py:42-59` | `POST /products` lee el token pero no lo valida | Crear un producto sin token responde `201` |
| A3 | `products.py:51`, `categories.py:54` | El id se calcula con `len(lista) + 1`, que se repite cuando hay huecos (por ejemplo, tras eliminar una categoría) | Con ids 1, 2 y 4, el siguiente id calculado es 4 y queda repetido |
| A4 | `categories.py:50` | `nombre in categories` compara un texto contra una lista de diccionarios | Se puede crear dos veces la categoría `men` |
| A5 | `favorites.py:12` | Usa `favorites.json`, que no existe | `POST /favorites` responde éxito pero `GET` devuelve `[]` |
| A6 | `favorites.py:69` | Llama a `save_favorites()`, que no existe | `DELETE /favorites` responde `500 AttributeError` |
| A7 | `products.py:57-58`, `categories.py:58-61`, `favorites.py:46-47` | Doble inserción: el recurso agrega el registro a la lista que devuelve la conexión, que es la misma referencia que `self.data[...]`, y luego `add_*` lo agrega de nuevo antes de guardar | Cada `POST` guarda el registro dos veces. Los ids duplicados 21 y 23 de `db.json` son registros idénticos causados por este error |
| A8 | `app.py` (registro de rutas) | `/products` y `/products/<id>` comparten la misma clase, así que `POST` y `DELETE` reciben un id que sus métodos no aceptan | `POST /products/1`, `POST /categories/1` y `DELETE /categories/1` responden `500 TypeError` |

Errores menores:
- `categories.py:85` compara un nombre contra un diccionario, así que la lista en memoria no se actualiza.
- `categories.py:72` llama a `parse_args()` antes de definir los argumentos.
- `/auth` sin cuerpo JSON responde `415` sin un mensaje claro.

### 2.2 Code smells y problemas de diseño

| # | Smell | Ubicación | Principio afectado |
|---|---|---|---|
| B1 | Código duplicado: `is_valid_token` copiada 3 veces y la validación del token repetida 8 veces | Todos los endpoints | DRY |
| B2 | Acoplamiento fuerte: cada recurso crea su propio `DatabaseConnection('db.json')` con la ruta escrita en el código | `__init__` de cada recurso | DIP |
| B3 | Clase que hace de todo: `DatabaseConnection` gestiona las tres entidades y repite la lógica de escritura | `utils/database_connection.py` | SRP, DRY |
| B4 | Baja cohesión: los recursos mezclan HTTP, autenticación, validación, reglas de negocio y persistencia | Todos los endpoints | SRP |
| B5 | Valores escritos a mano: credenciales, token y rutas de archivos | `auth.py`, endpoints | Configuración externa |
| B6 | Errores manejados con `print` en lugar de excepciones | `database_connection.py` | Manejo de errores |
| B7 | Código muerto: carga de `db.json` sin uso en `app.py`, imports sin usar, `parse_args()` sin uso, `print("*****")` de depuración | Varios | Clean Code |
| B8 | Inconsistencias: claves `mensaje`/`message`, errores de tipeo (`acces`, `wrond`), orden de prioridad entre filtro y `product_id` | Varios | Clean Code |
| B9 | Falta validación: se puede crear un producto con una categoría inexistente | `products.py` | Integridad de datos |

## 3. Soluciones propuestas

| Tipo | Patrón | Problemas que resuelve |
|---|---|---|
| Creacional | Singleton (`JsonDatabase`) | B2, B3, A5 |
| Creacional | Factory (`create_app`) | B2 |
| Estructural | Decorator (`@token_required`) | B1, A1, A2 |
| Estructural | Repository | B3, B4, A3, A4, A6 |
| Estructural | Facade / capa de servicios | B4, B9 |
| Comportamiento | Strategy (validación del token) | B5, A1 |
| Comportamiento | Template Method (`BaseRepository`) | B3 |

## 4. Aplicación de las soluciones

### 4.1 Configuración centralizada (commit 2)

**Problemas atendidos:** B5, A1, A5.

Se creó `config.py`, que concentra la ruta de la base de datos, las credenciales y
el token. Cada valor se puede sobrescribir con una variable de entorno
(`DATABASE_PATH`, `AUTH_USERNAME`, `AUTH_PASSWORD`, `AUTH_TOKEN`).

- `endpoints/auth.py` valida las credenciales y entrega el token desde `config`.
- Los tres recursos validan contra `config.AUTH_TOKEN` y abren `config.DATABASE_PATH`.

**Efectos:**
- A1 corregido: `/auth` entrega el mismo token que validan los endpoints.
- A5 corregido: `FavoritesResource` ya no apunta a `favorites.json` (inexistente),
  sino a `db.json`, que contiene la colección `favorites`.
- La ruta de la base de datos es absoluta, por lo que la app funciona sin importar
  desde qué carpeta se ejecute.

**Verificación:** el token entregado por `/auth` es aceptado por `/products` y
`/categories` (200), un login inválido responde 401 y `POST /favorites` persiste
el favorito.

### 4.2 Singleton `JsonDatabase` (commit 3)

**Patrón:** Singleton (creacional). **Problemas atendidos:** B3, B6, A6, A7.

Se creó `data/json_database.py` con la clase `JsonDatabase`, el único punto de
acceso al archivo JSON:

- `__new__` garantiza una sola instancia por proceso y rechaza un segundo
  archivo distinto, para evitar dos fuentes de verdad.
- Carga el archivo una sola vez y lo mantiene en memoria. Las escrituras se
  serializan con un `RLock`.
- `get_collection` devuelve una **copia** (`deepcopy`) y `save_collection`
  reemplaza la colección y la persiste.
- La escritura es atómica: se escribe un `.tmp` y luego se reemplaza el
  archivo con `os.replace`.
- Los errores de lectura lanzan `DatabaseError` en lugar de hacer `print` y continuar.

`utils/database_connection.py` se redujo a un **adaptador temporal** que delega
en `JsonDatabase`, para que los endpoints sigan funcionando sin cambios mientras
se introducen los repositorios.

**Efectos:**
- B3: la lógica de escritura, antes repetida 4 veces, quedó en un único método.
- B6: los errores ya no se ocultan.
- A7 corregido: al devolver copias, la lista del recurso ya no comparte
  referencia con el estado interno y cada `POST` guarda un solo registro.
- A6 corregido: el adaptador implementa `save_favorites`, así que `DELETE /favorites`
  responde 200.

**Verificación:** todos los GET responden 200. `POST /products` pasa de 24 a 25
registros (antes eran 2 por inserción). `POST`, `GET` y `DELETE /favorites`
funcionan. `DELETE /categories` elimina la categoría. Dos instancias de
`JsonDatabase` son el mismo objeto y un archivo inexistente lanza `DatabaseError`.

### 4.3 Repository y Template Method (commit 4)

**Patrones:** Repository (acceso a datos) y Template Method (comportamiento).
**Problemas atendidos:** A3, A4, B3, B4 y el error menor de `categories.py:85`.

Se creó el paquete `repositories/`:

| Clase | Responsabilidad |
|---|---|
| `BaseRepository` | Template Method: `add` y `remove_where` fijan los pasos leer, modificar y persistir; las subclases personalizan el paso `_prepare_new` |
| `IdentifiedRepository` | Sobrescribe `_prepare_new` para asignar `id = max(id) + 1` y agrega `find_by_id` |
| `ProductRepository` | `find_by_category` (sin distinguir mayúsculas) |
| `CategoryRepository` | `find_by_name` y `remove_by_name` (sin distinguir mayúsculas) |
| `FavoriteRepository` | `remove(user_id, product_id)` |

Además, `JsonDatabase` incorporó `update_collection`, que ejecuta lectura,
modificación y escritura dentro del mismo lock. Así, dos peticiones simultáneas
no pueden calcular el mismo id.

Los recursos ya no guardan listas en memoria ni conocen el archivo: delegan en
su repositorio. Se eliminó `utils/database_connection.py` (el adaptador temporal).

**Efectos:**
- A3 corregido: el id se calcula con `max + 1` en lugar de `len + 1`.
- A4 corregido: la búsqueda de duplicados compara por nombre, así que crear `Men`
  cuando existe `men` responde 400.
- Desaparece la lista en memoria desincronizada de `CategoriesResource`.
- B3 y B4: cada entidad tiene su repositorio y los endpoints ya no manipulan
  listas ni archivos.

**Verificación:** todos los GET responden 200 (404 para ids inexistentes).
`POST /products` asigna id 24 (el máximo existente es 23). Una categoría duplicada
responde 400 y un `DELETE` de una inexistente, 404. El ciclo de favoritos
(`POST`, `GET`, `DELETE`, `GET`) funciona. Con 20 `POST` concurrentes se
generaron 20 ids distintos (25 a 44).

### 4.4 Strategy y Decorator para la autenticación (commit 5)

**Patrones:** Strategy (comportamiento) y Decorator (estructural).
**Problemas atendidos:** A1, A2, B1 y el error menor de `/auth` sin cuerpo JSON.

Se creó el paquete `auth/`:

- `auth/strategies.py`: la interfaz `AuthStrategy` (`issue_token`, `is_valid`) y
  la implementación `StaticTokenAuthStrategy`, que toma las credenciales y el token
  de `config`. Los recursos dependen de la interfaz, así que el mecanismo se puede
  cambiar (por ejemplo, a JWT) sin tocar los endpoints.
- `auth/decorators.py`: el decorador `@token_required` lee el header
  `Authorization`, lo valida con la estrategia del recurso y solo entonces ejecuta
  el método.

Se eliminaron las 3 copias de `is_valid_token` y los 8 bloques de validación
repetidos. `@token_required` se aplica a los 8 métodos protegidos.

**Efectos:**
- B1: la regla de autenticación existe en un solo lugar.
- A2 corregido: `POST /products` sin token responde 401.
- A1 resuelto de raíz: el token se emite y se valida con la misma estrategia.
- `/auth` sin cuerpo JSON responde 401 en lugar de 415.
- El mensaje de error del token quedó unificado (`Unauthorized access token not found`).
- Seguridad: las comparaciones usan `hmac.compare_digest`, en tiempo constante,
  para evitar ataques de temporización.

**Verificación:** los 8 métodos protegidos responden 401 sin token, 401 con un
token inválido y su código normal (200 o 201) con el token válido. `/auth`
responde 200 con credenciales correctas y 401 con credenciales incorrectas, sin
cuerpo o con tipos inválidos.

### 4.5 Capa de servicios / Facade (commit 6)

**Patrón:** Facade (estructural). **Problemas atendidos:** B4, B9, parte de B7 y B8.

Se creó el paquete `services/`. Cada servicio ofrece a los endpoints una interfaz
simple que oculta los repositorios y las reglas de negocio:

| Servicio | Reglas de negocio |
|---|---|
| `ProductService` | Nombre obligatorio. **R1:** precio mayor o igual a 0. **B9:** la categoría debe existir, y se guarda con su nombre exacto (`Men` se guarda como `men`) |
| `CategoryService` | Nombre obligatorio, sin duplicados (sin distinguir mayúsculas), 404 si no existe |
| `FavoriteService` | **R2:** el producto debe existir. **R3:** no se repite el mismo favorito para un usuario |

Los servicios lanzan excepciones de dominio (`services/exceptions.py`:
`ValidationError`, `NotFoundError`, `ConflictError`) que no conocen HTTP. El
decorador `handle_service_errors` (`endpoints/errors.py`) las traduce a códigos
HTTP y se aplica a todos los métodos mediante `method_decorators` de Flask-RESTful.

Así quedan las capas:

| Capa | Responsabilidad |
|---|---|
| `endpoints/` | HTTP: leer la petición, llamar al servicio y devolver la respuesta |
| `services/` | Reglas de negocio |
| `repositories/` | Persistencia de cada entidad |
| `data/` | Acceso al archivo JSON |

**Efectos:**
- B4: cada capa tiene una sola responsabilidad.
- B9 corregido: un producto con una categoría inexistente responde 400.
- B7: desaparecen el `print("*****")`, el `parse_args()` antes de definir los
  argumentos y el `parse_args()` sin uso de `products.get`.
- B8: si llegan a la vez `product_id` y `?category=`, prevalece el `product_id`.

**Verificación:** se repitió la matriz de autenticación (401 en los 8 métodos).
Se probó cada regla:

- Categoría inexistente, nombre vacío y precio negativo responden 400.
- Una categoría duplicada (`BABIES` cuando existe `babies`) responde 400.
- Un `DELETE` repetido responde 404.
- Un favorito duplicado responde 400 y un favorito de un producto inexistente, 404.
- `GET /products/999` y `GET /categories/99` responden 404.

### 4.6 Factory `create_app` e inyección de dependencias (commit 7)

**Patrón:** Factory (creacional) e inyección de dependencias.
**Problemas atendidos:** B2 y parte de B7.

`app.py` define `create_app(database_path=None, auth_strategy=None)`, el único
lugar que conoce las implementaciones concretas:

1. Crea la instancia de `JsonDatabase` y la estrategia de autenticación.
2. Crea los repositorios y los servicios, una sola vez al arrancar.
3. Registra cada recurso con `resource_class_kwargs`, que le entrega su servicio
   y su estrategia ya construidos.

Los recursos reciben sus dependencias por constructor
(`__init__(self, service, auth_strategy)`) y ya no importan `config`,
`JsonDatabase` ni los repositorios. Se eliminó `default_auth_strategy()`.

**Efectos:**
- B2 (DIP): los endpoints dependen de abstracciones que reciben desde afuera.
- Las dependencias se construyen una vez, no en cada petición.
- Se puede probar la app con otra base de datos u otra estrategia sin modificar
  los recursos.
- B7: desaparece el código muerto de `app.py` (la carga sin uso de `db.json` y
  el `import json` a mitad del archivo).

**Verificación:** `python app.py` funciona igual que antes, así que las
instrucciones del README no cambian. Se repitieron la matriz de autenticación y
las pruebas de reglas de negocio. Con el cliente de pruebas de Flask se inyectó
una estrategia alternativa (`FixedTokenStrategy`): `/auth` entregó
`token-de-prueba`, ese token fue aceptado (200) y `abcd1234` fue rechazado (401),
todo sin cambiar ningún endpoint.

### 4.7 Limpieza final (commit 8)

**Problemas atendidos:** lo que quedaba de B7 y B8.

Se revisó el código con `pyflakes` (imports y variables sin uso) y `pycodestyle`
(estilo PEP 8). La mayor parte de B7 y B8 ya se había resuelto en los commits
anteriores. En este se corrigió lo restante:

- `POST /products` respondía con la clave `mensaje`; ahora usa `message`, como el
  resto de la API.
- `endpoints/auth.py` quedó ajustado a PEP 8 (E302 y W391).
- Se agregó `requirements.txt` con las versiones verificadas (`Flask==3.1.3`,
  `Flask-RESTful==0.3.10`).
- Se agregó `*.tmp` al `.gitignore`, para el archivo temporal de la escritura
  atómica de `JsonDatabase`.
- Se eliminó la carpeta `utils/`, que solo conservaba caché de Python del módulo
  eliminado en el commit 4.

**Verificación:** `pyflakes` y `pycodestyle` terminan sin hallazgos. En un entorno
virtual nuevo, instalado solo con `pip install -r requirements.txt`, la API
arranca y pasa la matriz de autenticación y las pruebas de reglas de negocio.

### 4.8 Recursos de colección y de elemento (commit 10)

**Problema atendido:** A8, encontrado al documentar las rutas en el README.

Flask-RESTful asocia todos los métodos de una clase a todas las URLs con que se
registra. Siguiendo la convención del framework, cada entidad con id quedó con dos
recursos:

| Recurso | Ruta | Métodos |
|---|---|---|
| `ProductsResource` | `/products` | GET (lista y filtro), POST |
| `ProductResource` | `/products/<id>` | GET |
| `CategoriesResource` | `/categories` | GET, POST, DELETE |
| `CategoryResource` | `/categories/<id>` | GET |

Además se creó `endpoints/base.py` con `ServiceResource`, que concentra el
constructor con inyección (`service`, `auth_strategy`) y `method_decorators`.
Así se elimina ese bloque, que estaba repetido en los tres recursos.

**Verificación:** `POST /products/1`, `DELETE /products/1`, `POST /categories/1` y
`DELETE /categories/1` responden 405 (antes, 500). `GET /products/2` y
`GET /categories/2` responden 200, o 404 si el id no existe, y 401 sin token. Se
repitieron la matriz de autenticación y las pruebas de reglas de negocio.

## 5. Supuestos y decisiones de diseño

- Se conservan las rutas y el formato de las respuestas originales, para no romper
  a los clientes existentes.
  La única excepción intencional es la clave `mensaje` de `POST /products`, que
  pasó a `message` para unificar el formato (commit 8).
- `db_bck.json` se conserva como respaldo de los datos originales.
- Los ids duplicados que ya trae `db.json` no se corrigen, porque son datos de
  entrada del proyecto. El refactor evita que se generen nuevos duplicados.
- El token se fija en `abcd1234`, el valor que validaban los endpoints, para que los
  clientes que ya usaban ese header sigan funcionando.
- La configuración usa variables de entorno con valores por defecto, para no
  exigir pasos adicionales al ejecutar el proyecto.
- `JsonDatabase` carga los datos una sola vez. Si `db.json` se edita a mano con
  la aplicación en ejecución, los cambios no se ven hasta reiniciarla.
- Se usa un adaptador temporal (`DatabaseConnection`) para refactorizar en pasos
  pequeños, manteniendo la API funcional en cada commit.
- Los nombres de categoría se comparan sin distinguir mayúsculas, igual que el
  filtro de productos por categoría que ya existía.
- Con `max(id) + 1`, si se elimina el registro con el id más alto, el siguiente
  registro reutiliza ese id. Nunca se duplica un id existente y, como los productos
  referencian la categoría por nombre, esto no rompe ninguna relación.
- `DELETE /favorites` responde 200 aunque el favorito no exista, conservando el
  comportamiento original.
- La estrategia de autenticación se inyecta desde `create_app` (commit 7). En el
  commit 5 se usó temporalmente `default_auth_strategy()`.
- El header `Authorization` conserva el formato original (el token sin el prefijo
  `Bearer`), para no romper a los clientes existentes.
- Se agregaron tres reglas de integridad que el original no tenía: R1 (precio no
  negativo), R2 (el favorito debe ser un producto existente) y R3 (sin favoritos
  duplicados).
- Los duplicados responden 400, como en el original, aunque 409 (Conflict) sería
  más preciso. La correspondencia está centralizada en `STATUS_CODES`, así que
  cambiarla es una línea.
- Las validaciones de "verificar y luego insertar" del servicio no son atómicas
  entre sí. Para el alcance del ejercicio (un archivo JSON y un único proceso) se
  consideró aceptable.
- `JsonDatabase` es un Singleton, así que un mismo proceso admite un solo archivo:
  llamar a `create_app` con otra ruta lanza `DatabaseError`. Se considera
  aceptable porque la aplicación usa una sola base de datos.

## 6. Diagramas y evidencias

### 6.1 Antes del refactor

```mermaid
flowchart LR
    APP["app.py"] --> AUTH["AuthenticationResource"]
    APP --> P["ProductsResource"]
    APP --> C["CategoriesResource"]
    APP --> F["FavoritesResource"]
    AUTH -. "emite abcd12345" .-> X1{{"Token distinto (A1)"}}
    P -. "is_valid_token copia 1" .-> X2{{"abcd1234 escrito en 3 archivos (B1)"}}
    C -. "is_valid_token copia 2" .-> X2
    F -. "is_valid_token copia 3" .-> X2
    P -- "new DatabaseConnection(db.json)" --> DB["DatabaseConnection<br/>clase que hace de todo (B3)"]
    C -- "new DatabaseConnection(db.json)" --> DB
    F -- "new DatabaseConnection(favorites.json)" --> DB
    DB --> J[("db.json")]
    DB -.-> NF[("favorites.json<br/>no existe (A5)")]
```

Cada recurso crea su propia conexión (B2), valida el token por su cuenta (B1) y
mezcla HTTP, reglas de negocio y persistencia (B4).

### 6.2 Después del refactor: capas y patrones

```mermaid
flowchart TB
    FAC["app.py: create_app()<br/>Factory"]
    CFG["config.py"]
    subgraph EP["endpoints/ (HTTP)"]
        AUTH["AuthenticationResource"]
        P["ProductsResource<br/>ProductResource"]
        C["CategoriesResource<br/>CategoryResource"]
        F["FavoritesResource"]
    end
    subgraph AU["auth/"]
        DEC["@token_required<br/>Decorator"]
        STR["AuthStrategy<br/>Strategy"]
    end
    subgraph SV["services/ (Facade)"]
        PS["ProductService"]
        CS["CategoryService"]
        FS["FavoriteService"]
    end
    subgraph RP["repositories/ (Repository + Template Method)"]
        PR["ProductRepository"]
        CR["CategoryRepository"]
        FR["FavoriteRepository"]
    end
    DB["JsonDatabase<br/>Singleton"]
    J[("db.json")]

    CFG --> FAC
    FAC -. "inyecta servicio y estrategia" .-> EP
    P --> DEC
    C --> DEC
    F --> DEC
    DEC --> STR
    AUTH --> STR
    P --> PS
    C --> CS
    F --> FS
    PS --> PR
    PS --> CR
    CS --> CR
    FS --> FR
    FS --> PR
    PR --> DB
    CR --> DB
    FR --> DB
    DB --> J
```

### 6.3 Diagrama de clases de los patrones

```mermaid
classDiagram
    class AuthStrategy {
        <<abstract>>
        +issue_token(username, password)
        +is_valid(token)
    }
    class StaticTokenAuthStrategy {
        -_username
        -_password
        -_token
        +issue_token(username, password)
        +is_valid(token)
    }
    AuthStrategy <|-- StaticTokenAuthStrategy

    class JsonDatabase {
        <<Singleton>>
        -_instance$
        -_data
        -_lock
        +get_collection(name)
        +save_collection(name, items)
        +update_collection(name, update)
    }

    class BaseRepository {
        <<Template Method>>
        +collection_name
        +find_all()
        +add(item)
        +remove_where(predicate)
        #_prepare_new(item, existing_items)
    }
    class IdentifiedRepository {
        +find_by_id(entity_id)
        #_prepare_new(item, existing_items)
    }
    class ProductRepository {
        +find_by_category(category)
    }
    class CategoryRepository {
        +find_by_name(name)
        +remove_by_name(name)
    }
    class FavoriteRepository {
        +find(user_id, product_id)
        +remove(user_id, product_id)
    }
    BaseRepository <|-- IdentifiedRepository
    IdentifiedRepository <|-- ProductRepository
    IdentifiedRepository <|-- CategoryRepository
    BaseRepository <|-- FavoriteRepository
    BaseRepository --> JsonDatabase : usa
```

- **Strategy:** los recursos solo conocen `AuthStrategy`. Una estrategia JWT sería
  otra subclase que se inyecta en `create_app`.
- **Template Method:** `add` fija los pasos (leer, preparar, agregar, persistir) y
  `IdentifiedRepository` redefine solo `_prepare_new` para asignar el id.
- **Singleton:** `_instance` es un atributo de clase; `__new__` siempre devuelve
  la misma instancia.

### 6.4 Diagrama de secuencia de `POST /products`

```mermaid
sequenceDiagram
    actor Cliente
    participant H as handle_service_errors
    participant T as token_required
    participant S as AuthStrategy
    participant R as ProductsResource
    participant PS as ProductService
    participant PR as ProductRepository
    participant DB as JsonDatabase

    Cliente->>H: POST /products (Authorization)
    H->>T: ejecuta el método decorado
    T->>S: is_valid(token)
    alt token ausente o inválido
        S-->>T: False
        T-->>Cliente: 401
    end
    T->>R: post()
    R->>PS: create_product(name, category, price)
    PS->>PS: valida nombre, precio (R1) y categoría (B9)
    alt regla incumplida
        PS-->>H: ValidationError
        H-->>Cliente: 400 {message}
    end
    PS->>PR: add(producto)
    PR->>DB: update_collection("products", append)
    Note over DB: lock, _prepare_new (id = max + 1)<br/>y escritura atómica (.tmp y os.replace)
    DB-->>PR: producto con id
    PR-->>PS: producto
    PS-->>R: producto
    R-->>Cliente: 201 {message, product}
```

### 6.5 Resultados antes y después

| # | Hallazgo | Commit | Antes | Después |
|---|---|---|---|---|
| A1 | Token del login rechazado | `e8a2047`, `1b119c9` | 401 con el token de `/auth` | 200 |
| A2 | `POST /products` sin token | `1b119c9` | 201 | 401 |
| A3 | Id con `len + 1` | `b9c4c49` | Ids repetidos si hay huecos | `max + 1` |
| A4 | Categoría duplicada | `b9c4c49` | 201, se duplica | 400 |
| A5 | Favoritos no se guardan | `e8a2047` | `GET` devuelve `[]` | Se guardan |
| A6 | `DELETE /favorites` | `0e48a8a` | 500 `AttributeError` | 200 |
| A7 | Doble inserción | `0e48a8a` | 2 registros por `POST` | 1 registro |
| A8 | Método no soportado en una ruta con id | `e137266` | 500 `TypeError` | 405 |
| B1 | Validación de token duplicada | `1b119c9` | 3 funciones y 8 bloques | 1 decorador y 1 estrategia |
| B2 | Acoplamiento a la base de datos | `544ed9f` | Cada recurso crea sus dependencias | Inyectadas por `create_app` |
| B3 | Clase que hace de todo | `0e48a8a`, `b9c4c49` | Escritura repetida 4 veces | `JsonDatabase` + repositorios |
| B4 | Baja cohesión | `c92fd18` | HTTP, negocio y datos mezclados | Capas separadas |
| B5 | Valores escritos a mano | `e8a2047` | En el código | `config.py` + variables de entorno |
| B6 | Errores con `print` | `0e48a8a` | Fallos silenciosos | `DatabaseError` |
| B7 | Código muerto | `c92fd18`, `544ed9f`, `e244197` | Imports y código sin uso | `pyflakes` sin hallazgos |
| B8 | Inconsistencias | `1b119c9`, `c92fd18`, `e244197` | `mensaje`/`message`, `acces` | Formato unificado |
| B9 | Categoría inexistente | `c92fd18` | 201 | 400 |

### 6.6 Capturas de pantalla

Pruebas realizadas con Insomnia sobre la versión refactorizada.

**Login: `POST /auth` devuelve el token**

![Login](docs/capturas/01-login.png)

**`POST /products` sin token responde 401 (antes respondía 201)**

![Sin token](docs/capturas/02-sin-token.png)

**`POST /products` con una categoría inexistente responde 400**

![Categoría inexistente](docs/capturas/03-categoria-inexistente.png)

**`POST /categories` con `Men` cuando ya existe `men` responde 400**

![Categoría duplicada](docs/capturas/04-categoria-duplicada.png)

**`POST /favorites` agrega el favorito (201)**

![Crear favorito](docs/capturas/05-favoritos-crear.png)

**`POST /favorites` repetido responde 400 por la regla R3 (sin favoritos duplicados)**

![Validación de favorito duplicado](docs/capturas/05-favoritos-validacion.png)

**`GET /favorites` devuelve un solo registro: ya no hay doble inserción (A7)**

![Consultar favoritos](docs/capturas/05-favoritos-consultar.png)

**Historial de commits en GitHub**

![Historial de commits](docs/capturas/06-historial-commits.png)

## 7. Reflexión personal

### Lo más fácil

Identificar los code smells más evidentes. La validación del token copiada en
cada método, las credenciales y rutas escritas directamente en el código y la
clase `DatabaseConnection` que hacía de todo saltaban a la vista con solo leer
los archivos. También fue sencillo aplicar el patrón **Decorator**: Python lo
soporta de forma nativa, y con `@token_required` desaparecieron 8 bloques
repetidos y se corrigió de paso un endpoint que nunca validaba el token (A2).

### Lo más desafiante

- **Los errores ocultos detrás de otros errores.** Al corregir que los favoritos
  no se guardaban (A5), apareció que cada registro se guardaba dos veces (A7).
  Ese error ya existía en productos y categorías, y explicaba los ids duplicados
  de `db.json` que yo había atribuido a otra causa (A3). Tuve que corregir mi
  propio diagnóstico. Aprendí que un hallazgo no está confirmado hasta
  reproducirlo, y que corregir un error puede dejar a la vista otro.
- **Refactorizar sin romper nada.** Mantener la API funcionando en cada commit
  me obligó a avanzar en pasos pequeños, por ejemplo con un adaptador temporal
  que convivió con el Singleton hasta que los repositorios lo reemplazaron.
  Requirió más planeación que reescribir todo de una vez, pero cada cambio quedó
  verificado y trazable en el historial.
- **Problemas que no se ven a simple vista.** La concurrencia (dos peticiones
  simultáneas podían calcular el mismo id) y el error 500 en las rutas con id
  (A8) solo aparecieron al probar casos fuera del flujo normal o al documentar
  la API. Documentar resultó ser también una forma de revisar el código.

### Los patrones más útiles

- **Strategy + Decorator:** fue la combinación con mayor impacto. Centralizaron
  la autenticación, corrigieron dos errores (A1, A2) y permiten cambiar el
  mecanismo, por ejemplo a JWT, sin tocar los endpoints. Lo comprobé inyectando
  una estrategia distinta con el cliente de pruebas de Flask.
- **Repository + Template Method:** separaron la persistencia del resto y
  dejaron en un solo lugar el flujo de leer, modificar y guardar, donde además
  se resolvió la asignación de ids.
- **Facade (capa de servicios) y Factory:** con la capa de servicios cada clase
  quedó con una sola responsabilidad. La `create_app` hizo explícitas las
  dependencias y facilitó las pruebas.
- **Singleton:** fue el menos convincente. Garantiza un único punto de acceso al
  archivo, pero introduce estado global y choca con la inyección de dependencias
  (no permite dos bases de datos en el mismo proceso). Como `create_app` ya crea
  una sola instancia y la inyecta, en un proyecto real probablemente prescindiría
  de él.

### Lo que aplicaré en futuros proyectos

- Ejecutar y probar el software **antes** de cambiarlo, para tener una línea base
  con la cual comparar.
- Escribir **pruebas automatizadas** desde el inicio. En este proyecto verifiqué
  cada commit de forma manual con `curl`. Funcionó, pero con pruebas en `pytest`
  la verificación habría sido más rápida y repetible.
- Hacer commits pequeños y documentar a medida que avanzo, no al final.
- Usar los patrones como un medio y no como un fin: elegirlos a partir de un
  problema concreto y evaluar su costo, como en el caso del Singleton.
