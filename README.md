# 📚 API Biblioteca con Django REST Framework y Token Authentication

Proyecto demostrativo desarrollado en clases para la **Unidad III de Programación Backend con Django**.
Implementa una API REST sencilla para gestionar **libros** y **autores**, protegida mediante **autenticación por token** de Django REST Framework y conectada a una base de datos **MariaDB**.

> 🎓 Este repositorio tiene fines educativos. La configuración está pensada para un entorno de desarrollo local, **no para producción**.

> [!CAUTION]
> **🔴 SECRET_KEY expuesta — uso exclusivamente académico**
>
> El archivo `eval_iii_rev/settings.py` contiene la `SECRET_KEY` de Django escrita directamente en el código, junto con `DEBUG = True` y credenciales de base de datos sin contraseña.
> Esto se ha dejado así **intencionalmente y sólo con fines académicos**, para simplificar la demostración en clases.
> **Esta clave y esta configuración no serán utilizadas nunca en producción.** En un proyecto real, la `SECRET_KEY` debe generarse de forma única, mantenerse en secreto y cargarse desde variables de entorno (ver [Nota de seguridad](#️-nota-de-seguridad)).

---

## 📑 Contenido

1. [Objetivos de aprendizaje](#-objetivos-de-aprendizaje)
2. [Tecnologías utilizadas](#-tecnologías-utilizadas)
3. [Estructura del proyecto](#-estructura-del-proyecto)
4. [Modelos: Autor y Libro](#-modelos-autor-y-libro)
5. [Configuración clave en `settings.py`](#-configuración-clave-en-settingspy)
6. [MariaDB portable en Windows (sin permisos de administrador)](#-mariadb-portable-en-windows-sin-permisos-de-administrador)
7. [Entorno virtual (venv) en Windows](#-entorno-virtual-venv-en-windows)
8. [Instalación y puesta en marcha](#-instalación-y-puesta-en-marcha)
9. [Creación de usuarios y panel `admin/`](#-creación-de-usuarios-y-panel-admin)
10. [Autenticación: login y logout con token](#-autenticación-login-y-logout-con-token)
11. [Decoradores y su importancia](#-decoradores-y-su-importancia)
12. [Endpoints de la API](#-endpoints-de-la-api)
13. [Probando la API](#-probando-la-api)
14. [Errores comunes](#-errores-comunes)
15. [Nota de seguridad](#️-nota-de-seguridad)

---

## 🎯 Objetivos de aprendizaje

- Construir una API REST con **Django REST Framework (DRF)**.
- Conectar Django a una base de datos **MariaDB/MySQL**.
- Proteger endpoints mediante **autenticación por token**.
- Comprender el rol de los **decoradores** `@api_view` y `@permission_classes`.
- Usar **serializadores** para validar y convertir datos entre JSON y modelos.
- Gestionar usuarios con `createsuperuser` y el panel de administración.

---

## 🛠 Tecnologías utilizadas

| Tecnología | Uso |
|---|---|
| Python 3.12 | Lenguaje base |
| Django 6.1.3 | Framework web |
| Django REST Framework 3.18.3 | Construcción de la API |
| `rest_framework.authtoken` | Autenticación por token |
| MariaDB 12.3.2 (ZIP portable, ejecutado desde `E:`) | Base de datos |
| DBeaver / HeidiSQL / VS Code / PyCharm (a elección) | Cliente para administrar la base de datos |
| `mysqlclient` 2.3.2 | Conector entre Django y MariaDB |

Las versiones exactas utilizadas en el equipo de clases están en [`requirements.txt`](requirements.txt).

---

## 📂 Estructura del proyecto

```
pbe_u3_proyecto4-2026/
├── manage.py
├── requirements.txt       # Dependencias del proyecto
├── eval_iii_rev/          # Configuración del proyecto
│   ├── settings.py        # ⚠️ Base de datos, apps instaladas y DRF
│   └── urls.py            # Rutas de la API
├── biblioteca/            # App principal (modelos Autor y Libro)
│   ├── models.py
│   ├── serializers.py
│   ├── views.py           # CRUD de libros
│   └── migrations/
└── login_app/             # App de autenticación
    └── views.py           # login y logout con token
```

---

## 🧩 Modelos: Autor y Libro

La app `biblioteca` define dos modelos relacionados **uno a muchos**: un autor puede tener muchos libros.

```python
class Autor(models.Model):
    nombre = models.CharField(max_length=100)
    nacionalidad = models.CharField(max_length=50)
    anio_nacimiento = models.IntegerField()

class Libro(models.Model):
    titulo = models.CharField(max_length=200)
    isbn = models.CharField(max_length=20, unique=True)
    anio_publicacion = models.IntegerField()
    autor = models.ForeignKey(Autor, on_delete=models.CASCADE, related_name='autor')
```

- `ForeignKey` crea la relación: cada libro pertenece a un autor.
- `on_delete=models.CASCADE`: si se elimina un autor, se eliminan sus libros.
- `unique=True` en `isbn` impide registrar dos libros con el mismo ISBN.

Los **serializadores** (`biblioteca/serializers.py`) usan `ModelSerializer` para transformar los objetos a JSON y validar los datos que llegan en cada petición:

```python
class LibroSerializer(serializers.ModelSerializer):
    class Meta:
        model = Libro
        fields = '__all__'
```

---

## ⚙️ Configuración clave en `settings.py`

Este archivo es el **corazón del proyecto**. Hay tres bloques que deben configurarse correctamente para que todo funcione.

### 1. `INSTALLED_APPS`: registrar DRF y authtoken

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'biblioteca',                 # app del proyecto
    'rest_framework',             # Django REST Framework
    'rest_framework.authtoken',   # Modelo Token para autenticación
    'login_app',                  # app de login/logout
]
```

**¿Por qué es importante?**

- `rest_framework` habilita los decoradores, serializadores, `Response` y la interfaz navegable de DRF.
- `rest_framework.authtoken` **agrega el modelo `Token`** a la base de datos. Sin esta línea:
  - `python manage.py migrate` **no crea** la tabla `authtoken_token`.
  - `from rest_framework.authtoken.models import Token` falla o lanza error al usarse.
  - El login no puede generar tokens.
- Después de agregar `authtoken`, **siempre** hay que ejecutar `python manage.py migrate`.

### 2. `DATABASES`: conexión a MariaDB

Por defecto Django usa SQLite. Para trabajar con MariaDB se reemplaza la configuración:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',  # MariaDB usa el mismo motor que MySQL
        'NAME': 'proyecto4',                   # Nombre de la BD (debe existir previamente)
        'USER': 'root',
        'PASSWORD': '',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

**Puntos a considerar:**

- La base de datos **debe crearse antes** en MariaDB (Django crea las tablas, no la base de datos).
- El servidor `mariadbd` debe estar **corriendo** (ver [MariaDB portable en Windows](#-mariadb-portable-en-windows-sin-permisos-de-administrador)).
- La versión de MariaDB debe ser **compatible con Django**: Django 5.0 en adelante ya no soporta MariaDB 10.4, que es la que trae XAMPP.
- Se necesita instalar el conector `mysqlclient`.
- Usuario `root` sin contraseña es aceptable **solo en desarrollo local**.

### 3. `REST_FRAMEWORK`: autenticación y permisos globales

```python
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework.authentication.TokenAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    )
}
```

- `TokenAuthentication`: DRF buscará el header `Authorization: Token <clave>` en cada petición para identificar al usuario.
- `IsAuthenticated`: por defecto, **todas** las vistas exigen usuario autenticado. Las vistas que deben ser públicas (como el login) lo indican explícitamente con `AllowAny`.

---

## 🐬 MariaDB portable en Windows (sin permisos de administrador)

### ¿Por qué no usamos XAMPP?

- **Versión incompatible:** XAMPP incluye **MariaDB 10.4**, que dejó de ser soportada por Django a partir de la **versión 5.0**. Con Django 6.1 aparece un error como `NotSupportedError: MariaDB 10.x or later is required (found 10.4.x)` al ejecutar `migrate`.
- **Equipos del laboratorio:** el disco `C:` está protegido con **Deep Freeze** (todo lo que se guarde ahí se pierde al reiniciar) y no contamos con **permisos de administrador**, por lo que no podemos instalar MariaDB como servicio de Windows.

**Solución:** usar la versión **ZIP (portable)** de MariaDB, descomprimida y con sus datos en el disco `E:`, que no está congelado. Así cada estudiante conserva sus bases de datos entre clases.

> En clases partimos con **MariaDB 12.3.2**. Cualquier versión actual descargada desde el sitio oficial funciona de la misma forma.

### 1. Descargar el ZIP oficial

1. Ir a [mariadb.org/download](https://mariadb.org/download/).
2. Elegir la versión, sistema operativo **Windows**, arquitectura **x86_64** y paquete **ZIP file** (no el instalador `.msi`).
3. Descomprimir en `E:`, por ejemplo:

```
E:\mariadb-12.3.2-winx64\
├── bin\        # mariadbd.exe, mariadb.exe, mariadb-install-db.exe, mariadb-admin.exe...
├── include\
├── lib\
└── share\
```

### 2. Inicializar el directorio de datos (solo la primera vez)

Desde una terminal (CMD o PowerShell) en la carpeta de MariaDB:

```powershell
cd E:\mariadb-12.3.2-winx64
bin\mariadb-install-db.exe --datadir=E:\mariadb-12.3.2-winx64\data
```

Esto crea la carpeta `data\` con las bases de datos del sistema y un archivo `my.ini` de configuración. El usuario `root` queda **sin contraseña**, que es lo que espera `settings.py` en este proyecto.

> ⚠️ **No** ejecutar `mariadb-install-db` otra vez sobre una carpeta `data\` existente. Este paso se hace **una sola vez**.

### 3. Levantar el servidor (cada clase)

Abrir una terminal y **dejarla abierta** mientras se trabaja:

```powershell
cd E:\mariadb-12.3.2-winx64
bin\mariadbd.exe --defaults-file=E:\mariadb-12.3.2-winx64\data\my.ini --console
```

- `--console` muestra los mensajes del servidor en la terminal.
- Cuando aparezca `ready for connections`, el servidor está escuchando en `localhost:3306`.
- Si se cierra esa terminal, se detiene el servidor y Django no podrá conectarse.

### 4. Detener el servidor correctamente

Al terminar la clase, desde **otra** terminal:

```powershell
E:\mariadb-12.3.2-winx64\bin\mariadb-admin.exe -u root shutdown
```

Apagarlo así evita que las tablas queden dañadas.

### 5. Elegir un cliente de base de datos

Cada estudiante puede usar el cliente que prefiera. Todos se conectan con los mismos datos:

| Parámetro | Valor |
|---|---|
| Host | `localhost` |
| Puerto | `3306` |
| Usuario | `root` |
| Contraseña | *(vacía)* |
| Base de datos | `proyecto4` |

Opciones recomendadas:

- **DBeaver Community:** multiplataforma. Elegir la conexión **MariaDB**. La primera vez descarga el driver automáticamente.
- **HeidiSQL:** liviano. Tiene versión **portable**, útil sin permisos de administrador.
- **Extensión de VS Code:** por ejemplo *Database Client* o *SQLTools* con el driver de MySQL/MariaDB.
- **Cliente integrado de PyCharm:** panel *Database → + → Data Source → MariaDB*, según la edición de PyCharm.
- **Consola incluida en el ZIP:** `bin\mariadb.exe -u root`.

---

## 🐍 Entorno virtual (venv) en Windows

Un **entorno virtual** es una carpeta que contiene una instalación aislada de Python y sus librerías **solo para este proyecto**. Así evitamos conflictos de versiones entre proyectos (por ejemplo, un proyecto con Django 5 y otro con Django 6) y no "ensuciamos" el Python global del equipo.

### Crear el entorno

Desde la carpeta raíz del proyecto (donde está `manage.py`):

```powershell
python -m venv venv
```

Esto crea la carpeta `venv/`. **No se sube a GitHub**: cada persona crea el suyo al clonar el proyecto.

### Activar el entorno

**PowerShell** (terminal por defecto de VS Code y Windows Terminal):

```powershell
venv\Scripts\Activate.ps1
```

**CMD** (Símbolo del sistema):

```cmd
venv\Scripts\activate.bat
```

Sabrás que está activo porque el prompt mostrará `(venv)` al inicio:

```
(venv) PS E:\web\pbe_u3_proyecto4-2026>
```

> ⚠️ **Error "la ejecución de scripts está deshabilitada en este sistema"** (PowerShell): Windows bloquea scripts por defecto. Para permitirlos solo en tu usuario:
>
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
> ```
>
> Si no tienes permisos para cambiarlo (por ejemplo, en un laboratorio), usa CMD con `activate.bat`.

### Comprobar que se usa el Python del entorno

```powershell
where.exe python
pip --version
```

La primera ruta debe apuntar a `...\venv\Scripts\python.exe`.

### Instalar y congelar dependencias

```powershell
pip install -r requirements.txt   # instalar las dependencias del proyecto
pip freeze > requirements.txt     # actualizar el archivo si agregas nuevas librerías
```

### Desactivar el entorno

```powershell
deactivate
```

### En PyCharm / VS Code

- **PyCharm:** *Settings → Project → Python Interpreter → Add Interpreter → Existing* y seleccionar `venv\Scripts\python.exe`.
- **VS Code:** `Ctrl + Shift + P` → *Python: Select Interpreter* → elegir el de `.\venv`.

### Ignorar el entorno en Git

Agregar al archivo `.gitignore`:

```
venv/
__pycache__/
```

---

## 🚀 Instalación y puesta en marcha

### 1. Clonar el repositorio

```powershell
git clone https://github.com/enriquepalaciosc/pbe_u3_proyecto4-2026.git
cd pbe_u3_proyecto4-2026
```

### 2. Crear y activar el entorno virtual

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

(Ver detalles en [Entorno virtual (venv) en Windows](#-entorno-virtual-venv-en-windows)).

### 3. Instalar dependencias

```powershell
pip install -r requirements.txt
```

> Los paquetes `django-stubs`, `djangorestframework-stubs` y `types-PyYAML` solo aportan autocompletado y tipado en el editor (PyCharm); no son necesarios para ejecutar el proyecto.

### 4. Crear la base de datos en MariaDB

Con el servidor `mariadbd` corriendo, desde tu cliente (DBeaver, HeidiSQL, VS Code, PyCharm) o la consola `bin\mariadb.exe -u root`:

```sql
CREATE DATABASE proyecto4 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. Aplicar migraciones

```bash
python manage.py makemigrations
python manage.py migrate
```

Esto crea las tablas de Django, de `biblioteca` y la tabla `authtoken_token`.

### 6. Levantar el servidor

```bash
python manage.py runserver
```

La API quedará disponible en `http://127.0.0.1:8000/`.

---

## 👤 Creación de usuarios y panel `admin/`

Para probar la autenticación necesitamos al menos un usuario. Lo creamos con:

```bash
python manage.py createsuperuser
```

Se solicitará nombre de usuario, correo (opcional) y contraseña.

Luego ingresamos a **`http://127.0.0.1:8000/admin/`** con esas credenciales. Desde el panel podemos:

- Ver y crear **usuarios** (Users).
- Ver los **tokens** generados (sección *Auth Token → Tokens*), gracias a `rest_framework.authtoken`.
- Crear tokens manualmente para un usuario, si se desea.

> ℹ️ **Decisión de diseño:** los modelos `Autor` y `Libro` **no se registran en el admin** (`biblioteca/admin.py` queda vacío a propósito). La gestión de libros se realiza a través de la **API**, usando los modelos (`models.py`) y sus serializadores (`serializers.py`). El panel `admin/` se usa únicamente para gestionar **usuarios y tokens**.

---

## 🔐 Autenticación: login y logout con token

La app `login_app` contiene dos vistas.

### Login — `POST /login`

1. Recibe `username` y `password` en JSON.
2. Valida que no lleguen vacíos.
3. Usa `authenticate()` de Django para verificar las credenciales.
4. Si son correctas, obtiene o crea un token con `Token.objects.get_or_create(user=user)` y lo devuelve.

```json
// Petición
{ "username": "admin", "password": "mi_clave" }

// Respuesta 200 OK
{ "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b", "usuario": "admin", "user_id": 1 }
```

### Logout — `POST /logout`

Requiere estar autenticado. **Elimina el token** del usuario (`request.user.auth_token.delete()`), por lo que deja de ser válido y será necesario volver a hacer login para obtener uno nuevo.

### ¿Cómo se usa el token?

En cada petición a un endpoint protegido se envía el header:

```
Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b
```

> ⚠️ Fíjate que la palabra es `Token` (no `Bearer`) y va seguida de un espacio.

---

## 🎀 Decoradores y su importancia

Un **decorador** en Python es una función que "envuelve" a otra para agregarle comportamiento **sin modificar su código interno**. Se escribe con `@` justo encima de la función.

En este proyecto usamos dos decoradores de DRF en todas las vistas:

```python
@api_view(['POST'])
@permission_classes([AllowAny])
def login(request):
    ...
```

### `@api_view([...])`

- Convierte una función normal de Django en una **vista de API de DRF**.
- Define **qué métodos HTTP acepta** (`GET`, `POST`, `PATCH`, `DELETE`...). Si llega otro método, DRF responde automáticamente `405 Method Not Allowed`.
- Habilita `request.data` (lectura del JSON enviado) y el uso de `Response`.
- Aplica la autenticación configurada (`TokenAuthentication`).

### `@permission_classes([...])`

- Define **quién puede acceder** a la vista, sobrescribiendo el permiso global de `settings.py`.
- `IsAuthenticated`: solo usuarios con token válido. Sin token → `401 Unauthorized`.
- `AllowAny`: acceso libre. **Imprescindible en el login**, porque el usuario aún no tiene token; si no lo pusiéramos, nadie podría iniciar sesión.

### ¿Por qué importa el orden?

`@api_view` debe ir **siempre arriba** (es el decorador más externo). Los decoradores se aplican de abajo hacia arriba, y `@permission_classes` solo deja la configuración preparada para que `@api_view` la use al construir la vista. Si se invierte el orden, los permisos no se aplican correctamente.

| Vista | Métodos | Permiso |
|---|---|---|
| `login` | POST | `AllowAny` |
| `logout` | POST | `IsAuthenticated` |
| `crear_libro` | POST, PUT | `IsAuthenticated` |
| `listar_libros` | GET | `IsAuthenticated` |
| `modificar_libro` | PATCH | `IsAuthenticated` |
| `eliminar_libro` | DELETE | `IsAuthenticated` |

---

## 🌐 Endpoints de la API

| Método | Ruta | Descripción | Requiere token |
|---|---|---|---|
| POST | `/login` | Inicia sesión y devuelve el token | ❌ |
| POST | `/logout` | Cierra sesión (elimina el token) | ✅ |
| GET | `/libros` | Lista todos los libros | ✅ |
| POST | `/libro/crear` | Crea un libro | ✅ |
| PATCH | `/libro/modificar/<id>` | Modifica un libro | ✅ |
| DELETE | `/libro/eliminar/<id>` | Elimina un libro | ✅ |
| — | `/admin/` | Panel de administración de Django | Usuario staff |

### Ejemplo de cuerpo para crear un libro

```json
{
  "titulo": "Cien años de soledad",
  "isbn": "978-0307474728",
  "anio_publicacion": 1967,
  "autor": 1
}
```

> El campo `autor` corresponde al **id** de un autor existente.

### Modificación parcial con PATCH

La vista `modificar_libro` usa `partial=True` en el serializador. Esto permite enviar **solo los campos que se quieren cambiar**, que es el significado del método PATCH (a diferencia de PUT, que reemplaza el recurso completo):

```python
serializado = LibroSerializer(libro_obtenido, data=request.data, partial=True)

if serializado.is_valid():
    serializado.save()
    return Response(serializado.data, status=status.HTTP_200_OK)

# si los datos no son válidos, se devuelven los errores
return Response(serializado.errors, status=status.HTTP_400_BAD_REQUEST)
```

```json
// PATCH /libro/modificar/1
{ "anio_publicacion": 1968 }
```

> Sin `partial=True`, DRF exigiría enviar todos los campos obligatorios. Y sin el último `return`, si los datos fueran inválidos la vista no devolvería ninguna respuesta y Django lanzaría un error.

### Códigos de respuesta utilizados

| Código | Significado |
|---|---|
| `200 OK` | Petición exitosa |
| `201 Created` | Recurso creado |
| `202 Accepted` | Logout realizado |
| `204 No Content` | Recurso eliminado |
| `400 Bad Request` | Datos inválidos |
| `401 Unauthorized` | Sin token o credenciales incorrectas |
| `404 Not Found` | El libro no existe |
| `405 Method Not Allowed` | Método HTTP no permitido en esa ruta |

---

## 🧪 Probando la API

Se recomienda usar **Postman**, **Thunder Client** (VS Code) o **curl**.

**1. Login**

```bash
curl -X POST http://127.0.0.1:8000/login \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "mi_clave"}'
```

**2. Listar libros con el token obtenido**

```bash
curl http://127.0.0.1:8000/libros \
  -H "Authorization: Token <tu_token>"
```

**3. Crear un libro**

```bash
curl -X POST http://127.0.0.1:8000/libro/crear \
  -H "Authorization: Token <tu_token>" \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Ficciones", "isbn": "978-8420633121", "anio_publicacion": 1944, "autor": 1}'
```

**4. Logout**

```bash
curl -X POST http://127.0.0.1:8000/logout \
  -H "Authorization: Token <tu_token>"
```

> 💡 Prueba también a llamar `/libros` **sin** el header `Authorization` o después del logout: deberías recibir `401 Unauthorized`.

---

## 🩹 Errores comunes

| Error | Causa probable | Solución |
|---|---|---|
| `Error loading MySQLdb module` | Falta el conector o el venv no está activo | Activar el venv y `pip install -r requirements.txt` |
| `No module named 'django'` | El venv no está activo | `venv\Scripts\Activate.ps1` |
| `Can't connect to MySQL server on 'localhost'` | `mariadbd` no está corriendo | Levantarlo en una terminal y dejarla abierta |
| `NotSupportedError: MariaDB 10.x or later is required (found 10.4.x)` | Se está usando el MariaDB de XAMPP | Usar el MariaDB ZIP portable (versión actual) |
| `Bind on TCP/IP port ... Do you already have another server running on port: 3306?` | Otro servidor ocupa el puerto (por ejemplo, el MySQL de XAMPP) | Detener ese servidor antes de levantar `mariadbd` |
| Las bases de datos desaparecen al reiniciar el equipo | La carpeta `data\` quedó en `C:` (Deep Freeze) | Ubicar MariaDB y su `data\` en `E:` |
| `Unknown database 'proyecto4'` | La BD no existe | Crearla con `CREATE DATABASE` |
| `no such table: authtoken_token` / tabla inexistente | Falta `authtoken` o migrar | Agregar a `INSTALLED_APPS` y ejecutar `migrate` |
| `Authentication credentials were not provided.` | No se envió el token | Agregar header `Authorization: Token <clave>` |
| `Invalid token.` | Token eliminado (logout) o mal copiado | Volver a hacer login |
| `405 Method Not Allowed` | Método HTTP incorrecto | Revisar la tabla de endpoints |

---

## ⚠️ Nota de seguridad

> [!CAUTION]
> 🔴 La `SECRET_KEY` incluida en este repositorio es **pública y de uso exclusivamente académico**. **Nunca será utilizada en producción** y no debe reutilizarse en ningún otro proyecto.

Este proyecto es **demostrativo**. Antes de llevar algo similar a producción:

- Mover `SECRET_KEY` y credenciales de BD a variables de entorno (por ejemplo, con `python-dotenv`).
- Establecer `DEBUG = False` y configurar `ALLOWED_HOSTS`.
- Usar un usuario de base de datos con contraseña y permisos limitados.

---

Desarrollado con fines académicos — Programación Backend, Unidad III. 🐍
