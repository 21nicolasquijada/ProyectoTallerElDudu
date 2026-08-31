# Despliegue en cPanel — Taller El Dudu

Guía para publicar el sitio en un hosting Linux con cPanel usando **Setup Python App**
(Passenger). Pensada para hacerse una sola vez.

---

## 0. Antes de empezar

Ten a mano:

- Acceso a **cPanel** del hosting.
- El **dominio** ya apuntando al hosting (`tallereldudu.cl`).
- El **WhatsApp del taller** para activar los avisos de citas (paso 7).
- Una forma de subir el código: Git (recomendado) o un `.zip`.

> **Importante:** el código va en una carpeta **fuera de `public_html`**
> (por ejemplo `~/tallerdudu`). Nunca subas el proyecto dentro de `public_html`:
> quedaría expuesto el `.env`, la base de datos y el código.

---

## 1. Subir el código

**Con Git (recomendado):** en cPanel → *Git Version Control* → *Create*, repositorio
`https://github.com/21nicolasquijada/ProyectoTallerElDudu.git`, ruta
`/home/USUARIO/tallerdudu`.

**Con zip:** descarga el repo como zip, súbelo con el *File Manager* a
`/home/USUARIO/tallerdudu` y descomprímelo ahí.

En ambos casos, la carpeta `tallerdudu/` debe contener `manage.py`,
`passenger_wsgi.py`, `requirements.txt`, etc.

---

## 2. Crear la aplicación Python

cPanel → **Setup Python App** → **Create Application**:

| Campo | Valor |
|---|---|
| Python version | La más nueva disponible (3.10 o superior) |
| Application root | `tallerdudu` |
| Application URL | `tallereldudu.cl` (dominio raíz) |
| Application startup file | `passenger_wsgi.py` |
| Application Entry point | `application` |

Guarda. cPanel crea un entorno virtual y muestra, arriba, un comando como:

```
source /home/USUARIO/virtualenv/tallerdudu/3.x/bin/activate && cd /home/USUARIO/tallerdudu
```

---

## 3. Instalar dependencias

Abre una **Terminal** en cPanel (o SSH), pega el comando `source ... activate` del
paso anterior y luego:

```bash
pip install -r requirements.txt
```

Si `pillow` o `pillow-heif` fallan al compilar, en la interfaz de *Setup Python App*
puedes agregarlos en **"Configuration files" / "Add package"**, o probar una versión
anterior. En la mayoría de los cPanel actuales `pip install` funciona directo.

---

## 4. Crear el archivo `.env`

Copia la plantilla y edítala:

```bash
cp .env.example .env
nano .env      # o edítalo desde el File Manager de cPanel
```

Completa como mínimo:

- **`DJANGO_SECRET_KEY`** — genera una nueva:
  ```bash
  python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"
  ```
- **`DEBUG=False`**
- **`ALLOWED_HOSTS=tallereldudu.cl,www.tallereldudu.cl`**
- **`SITE_DOMAIN=tallereldudu.cl`** y **`SITE_SCHEME=https`**
- Los datos de CallMeBot (ver paso 7; puedes dejarlos vacíos y completarlos después).

---

## 5. Base de datos y archivos estáticos

Con el entorno virtual activado y dentro de `~/tallerdudu`:

```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check --deploy
```

`check --deploy` puede avisar de `SECURE_HSTS_SECONDS` en 0: es esperado (ver paso 8).

---

## 6. Crear el usuario del panel

La base parte vacía. Crea el usuario para entrar a `/panel/`:

```bash
python manage.py createsuperuser
```

Usa un nombre de usuario y una **contraseña fuerte**. Estos son los datos que va a
usar el taller para administrar ofertas y citas.

---

## 7. Activar el aviso por WhatsApp

1. Desde el **WhatsApp que va a recibir los avisos** (el del taller), envía el mensaje
   `I allow callmebot to send me messages` al número **+34 644 51 95 23**.
2. Responde con una **API key**.
3. En `.env`:
   ```
   WHATSAPP_NOTIFY_ENABLED=True
   WHATSAPP_NOTIFY_CALLMEBOT_PHONE=569XXXXXXXX      (con código país, sin +)
   WHATSAPP_NOTIFY_CALLMEBOT_APIKEY=LA_API_KEY
   ```
4. Reinicia la app (paso 9).

> Mientras `WHATSAPP_NOTIFY_ENABLED=False`, las citas igual se guardan; solo no se
> manda el WhatsApp (queda anotado en `logs/app.log`).

---

## 8. HTTPS

- En cPanel → **SSL/TLS Status**, ejecuta **AutoSSL** sobre `tallereldudu.cl` y
  `www.tallereldudu.cl`.
- Con el certificado activo y el sitio cargando bien por `https://`, edita `.env`:
  ```
  SECURE_HSTS_SECONDS=31536000
  ```
  y reinicia. (Esto obliga a los navegadores a usar siempre https durante 1 año;
  hazlo solo cuando estés seguro de que el certificado va a seguir renovándose.)
- Casi todos los cPanel con AutoSSL ya redirigen http → https solos. Si el tuyo
  **no** lo hace, pon `SECURE_SSL_REDIRECT=True` en `.env`. Si eso provoca un
  **bucle de redirección**, vuelve a dejarlo en `False`.

---

## 9. Reiniciar la aplicación

Cada vez que cambies el `.env` o el código:

- cPanel → *Setup Python App* → botón **Restart**, **o**
- ```bash
  mkdir -p ~/tallerdudu/tmp && touch ~/tallerdudu/tmp/restart.txt
  ```

---

## 10. Comprobación final

- `https://tallereldudu.cl/` carga y se ve bien.
- `https://tallereldudu.cl/sitemap.xml` y `/robots.txt` responden.
- `https://tallereldudu.cl/panel/login/` deja entrar con el usuario del paso 6.
- Carga una oferta de prueba con foto → aparece en la portada, la foto se ve.
- Agenda una hora de prueba → llega el WhatsApp al taller → bórrala desde el panel.
- En **Google Search Console**, agrega la propiedad y envía el sitemap.

---

## Actualizaciones posteriores

```bash
cd ~/tallerdudu
git pull                       # o vuelve a subir los archivos
source .../activate
pip install -r requirements.txt   # solo si cambió requirements.txt
python manage.py migrate          # solo si hay migraciones nuevas
python manage.py collectstatic --noinput
# Restart de la app (paso 9)
```

El **CSS ya viene compilado** en `static/css/main.css`; no hace falta Node ni Tailwind
en el servidor.

---

## Notas

- **Respaldo:** descarga periódicamente `db.sqlite3` (y sus archivos `-wal`/`-shm` si
  existen) y la carpeta `media/`. Son los únicos datos que no están en Git.
- **`/media/`** lo sirve Django (`SERVE_MEDIA=True`). Para un sitio de este tamaño es
  suficiente. Si el hosting lo permite y quieres más rendimiento, puedes servir
  `media/` y `staticfiles/` directamente por Apache y poner `SERVE_MEDIA=False`.
- **Nunca** dejes `DEBUG=True` en el servidor.
