# Taller El Dudu — sitio web

Sitio Django para el taller de neumáticos y llantas "Taller El Dudu" (Viña del Mar, Chile).

## Estructura

- `core/` — home, servicios, ubicación, nosotros, agendar hora, modelos `Oferta` y `Cita`, SEO técnico (sitemap, robots.txt, JSON-LD).
- `dashboard/` — panel propio en `/panel/` para gestionar ofertas y citas (no usa el admin de Django).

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

### Ofertas

El sitio no tiene catálogo: lo único dinámico son las **ofertas**. El cliente
las carga a mano desde el panel (`/panel/ofertas/`) con foto, tipo
(neumático/llanta), precio de oferta y, opcionalmente, precio normal y
descripción. Aparecen en la sección "Ofertas" del inicio ordenadas por el campo
`orden` (menor primero) y solo si están marcadas como visibles.

### Agendar hora

`/agendar/` deja al cliente pedir una hora (nombre, teléfono, servicio, fecha,
bloque horario y descripción opcional). El formulario valida contra el horario
de atención y no permite bloques ya tomados. Cada solicitud queda como `Cita`
y el taller la ve en `/panel/citas/` (con contadores de hoy/próximas y filtro
de próximas) para contactar al cliente por teléfono o WhatsApp. Desde el panel
solo se puede eliminar una cita; no hay estados ni flujo de confirmación.

El horario de atención vive en un solo lugar, `core/horario.py`
(`HORARIO_SEMANA`): de ahí salen la tabla que se muestra en la web, los bloques
del formulario y la validación. Cambiar los horarios reales ahí.

**Aviso por WhatsApp al taller.** Al entrar una cita nueva, `core/notifications.py`
manda un WhatsApp al número del taller con los datos de la reserva. Usa
**CallMeBot** (gratis, sin cuenta). Para activarlo:

1. Desde el WhatsApp del taller, enviar `I allow callmebot to send me messages`
   al número `+34 644 51 95 23`. Responde con una API key.
2. En `.env`:

   ```
   WHATSAPP_NOTIFY_ENABLED=True
   WHATSAPP_NOTIFY_CALLMEBOT_APIKEY=<la API key que devolvió CallMeBot>
   # opcional, si el aviso va a otro número distinto al del negocio:
   WHATSAPP_NOTIFY_CALLMEBOT_PHONE=569XXXXXXXX
   ```

Mientras `WHATSAPP_NOTIFY_ENABLED=False`, cada cita solo deja en el log el mensaje
que se enviaría. El envío corre en un hilo aparte y nunca bloquea ni rompe el
guardado de la cita.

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

## Despliegue a producción (cPanel)

La guía paso a paso está en **[`docs/DESPLIEGUE.md`](docs/DESPLIEGUE.md)** (hosting Linux
con cPanel / Setup Python App / Passenger). Resumen:

1. Subir el código **fuera de `public_html`** (Git o zip).
2. cPanel → *Setup Python App* apuntando a `passenger_wsgi.py` / entry point `application`.
3. `pip install -r requirements.txt`.
4. Copiar `.env.example` a `.env` y completar `DJANGO_SECRET_KEY`, `DEBUG=False`,
   `ALLOWED_HOSTS`, `SITE_DOMAIN`, `SITE_SCHEME` y los datos de CallMeBot.
5. `python manage.py migrate && python manage.py collectstatic --noinput`.
6. `python manage.py createsuperuser` (la base parte vacía; este es el acceso al panel).
7. AutoSSL para https; luego subir `SECURE_HSTS_SECONDS` en `.env`.

Notas:

- El **CSS ya viene compilado** en `static/css/main.css`; no hace falta Node ni Tailwind
  en el servidor.
- **`/media/`** (fotos de ofertas) lo sirve Django con `SERVE_MEDIA=True` (por defecto).
  `robots.txt` permite rastrearlo para que Google indexe esas fotos.
- La configuración sensible por entorno vive toda en `.env` (ver `.env.example`):
  clave secreta, dominios, base de datos, rutas de media/logs, HSTS y los datos de
  CallMeBot (número y API key del taller).
- Coordenadas del taller: `settings.BUSINESS["lat"]`/`["lng"]` son **aproximadas**.
  Reemplazar por el pin real de Google Maps para el JSON-LD `LocalBusiness`.
- Tras publicar: **cambiar la contraseña del panel** y confirmar `DEBUG=False`.

## Imágenes

- **Ofertas:** al guardarse, cada foto se corrige de orientación (EXIF), se reescala a
  1280px de lado máximo y se reencoda a **WebP** (`Oferta._optimizar_imagen` en
  `core/models.py`). Acepta JPEG/PNG/HEIC de hasta 15MB. Togglear "visible" no reprocesa la foto.
- **Estáticas:** las imágenes de `static/img/` están en WebP (salvo `og-image.jpg` y los
  favicon PNG). Si se agregan nuevas, convertirlas antes de subirlas.
- Las `<img>` llevan `width`/`height` (evita saltos de layout) y aparecen con un fade
  suave vía `static/js/img-loading.js` + la utilidad `.js-fade`.

## SEO

- `/sitemap.xml` (con `priority`/`changefreq`/`lastmod`) y `/robots.txt` se generan
  dinámicamente (usan `SITE_DOMAIN`/`SITE_SCHEME` de `.env`). Bumpear
  `core.sitemaps.CONTENIDO_ACTUALIZADO` cuando cambie el contenido de las páginas.
- El panel (`/panel/`) está bloqueado en `robots.txt` y no aparece en el sitemap.
- `<title>` y meta description por página vienen del `extra_context` de cada vista
  (`core/views.py`); Open Graph y Twitter Card se derivan de ahí en `templates/base.html`.
- Datos estructurados JSON-LD (template tags en `core/templatetags/core_extras.py`):
  `LocalBusiness` con `geo`, `openingHoursSpecification` (derivado de `core/horario.py`),
  `sameAs` y `areaServed`; `WebSite`; `BreadcrumbList` en páginas internas; e `ItemList`
  de `Service` en `/servicios`.
