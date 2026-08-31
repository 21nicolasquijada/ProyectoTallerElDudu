"""Punto de entrada WSGI para Passenger (cPanel → "Setup Python App").

cPanel arranca la app importando `application` desde este archivo. La lógica real
vive en `tallerdudu/wsgi.py`; aquí solo aseguramos que la raíz del proyecto esté
en el path y que el módulo de settings esté definido.
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tallerdudu.settings")

from tallerdudu.wsgi import application  # noqa: E402
