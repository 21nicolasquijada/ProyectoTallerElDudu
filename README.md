# Taller El Dudu — sitio web

Sitio Django para el taller de neumáticos y llantas "Taller El Dudu" (Viña del Mar, Chile).

## Estructura

- `core/` — home, layout base, SEO técnico (sitemap, robots.txt, JSON-LD).
- `catalog/` — catálogo público de productos (neumáticos y llantas).
- `dashboard/` — panel propio en `/panel/` para cargar/editar productos (no usa el admin de Django).

## Requisitos

- Python 3.12+
- El entorno virtual `.venv/` ya está creado en este proyecto con las dependencias instaladas.

## Levantar en desarrollo

```powershell
.\.venv\Scripts\Activate.ps1
python manage.py runserver
```

Abrir http://127.0.0.1:8000/

### Panel de administración

URL: http://127.0.0.1:8000/panel/login/

Usuario inicial creado automáticamente:

- **Usuario:** `dudu`
- **Contraseña:** `PztVfxPKq8PW7i`

**Importante:** cambiar esta contraseña apenas se entregue el sitio (`python manage.py changepassword dudu`), o crear un usuario nuevo con `python manage.py createsuperuser` y eliminar este.

### Datos de ejemplo

Para simular el catálogo en producción hay un comando que crea neumáticos y
llantas falsos, con imágenes placeholder generadas (no hace falta subir fotos):

```powershell
python manage.py seed_catalog            # crea ~22 productos demo
python manage.py seed_catalog --clear     # los borra y los vuelve a crear
python manage.py seed_catalog --clear --only-clear   # solo los borra
```

Todos los productos demo quedan marcados con `[DEMO]` en la descripción. Hay que
**borrarlos** (con el comando de arriba o desde el panel) antes de publicar el
sitio con productos reales.

## Estilos (Tailwind CSS)

No usa Node/npm — se usa el CLI standalone de Tailwind (`bin/tailwindcss.exe`, no se sube a git).

Reconstruir CSS después de tocar clases en templates:

```powershell
.\bin\tailwindcss.exe -i .\static\src\input.css -o .\static\css\main.css --minify
```

Durante desarrollo, dejar corriendo en otra terminal:

```powershell
.\bin\tailwindcss.exe -i .\static\src\input.css -o .\static\css\main.css --watch
```

Si `bin/tailwindcss.exe` no existe (clon nuevo del repo), descargarlo de:
https://github.com/tailwindlabs/tailwindcss/releases/latest/download/tailwindcss-windows-x64.exe

## Antes de desplegar a producción

1. Copiar `.env.example` a `.env` y completar `DJANGO_SECRET_KEY`, `ALLOWED_HOSTS`, `SITE_DOMAIN`, `SITE_SCHEME`.
2. `python manage.py collectstatic`
3. Reconstruir el CSS con `--minify` (arriba) **antes** de collectstatic.
4. **Imágenes de productos (`/media/`):** Whitenoise sirve los archivos estáticos (CSS/JS/imágenes fijas) pero **no** sirve `/media/`. Según dónde se despliegue, hay que servir `/media/` desde el proxy (nginx, etc.) o migrar a un storage tipo S3 con `django-storages`. No dejar esto sin resolver en producción o las fotos de los productos no se van a ver.
5. Confirmar que `DEBUG=False` en `.env`.

## SEO

- `/sitemap.xml` y `/robots.txt` se generan dinámicamente (usan `SITE_DOMAIN`/`SITE_SCHEME` de `.env`).
- El panel (`/panel/`) está bloqueado en `robots.txt` y no aparece en el sitemap.
- Cada producto tiene JSON-LD tipo `Product`; el sitio completo tiene JSON-LD `LocalBusiness` con la dirección real.
