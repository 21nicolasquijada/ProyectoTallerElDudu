"""Carga productos de ejemplo (neumáticos y llantas falsos) para simular el
sitio en producción.

Genera imágenes placeholder con PIL, así no hace falta subir fotos reales.
Los productos creados quedan marcados en la descripción con "[DEMO]" para
poder borrarlos después sin tocar los reales.

Uso:
    python manage.py seed_catalog            # crea los productos demo
    python manage.py seed_catalog --clear    # borra los demo y los vuelve a crear
    python manage.py seed_catalog --clear --only-clear   # solo borra los demo
"""

from __future__ import annotations

import random
from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from PIL import Image, ImageDraw, ImageFont

DEMO_TAG = "[DEMO]"

FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
FONT_BLACK = "C:/Windows/Fonts/ariblk.ttf"

# Paleta del sitio
COL_BG = (13, 13, 13)
COL_CARD = (23, 23, 23)
COL_GOLD = (212, 160, 23)
COL_RED = (214, 35, 31)
COL_OFFWHITE = (245, 245, 245)
COL_MUTE = (120, 120, 120)

NEUMATICOS = [
    ("Michelin", "Primacy 4", "195/65 R15", 78990, 12, True),
    ("Michelin", "Pilot Sport 4", "225/45 R17", 129990, 6, True),
    ("Bridgestone", "Turanza T005", "205/55 R16", 84990, 8, False),
    ("Bridgestone", "Dueler H/T 684", "265/65 R17", 132900, 4, True),
    ("Goodyear", "Assurance MaxLife", "185/65 R15", 69990, 16, False),
    ("Goodyear", "EfficientGrip Performance", "205/60 R16", 88900, 0, False),
    ("Pirelli", "Cinturato P7", "225/50 R17", 121500, 5, False),
    ("Continental", "PowerContact 2", "175/70 R14", 58990, 20, False),
    ("Continental", "CrossContact ATR", "245/70 R16", 139900, 3, True),
    ("Firestone", "F-700", "175/65 R14", 46990, 14, False),
    ("Kumho", "Ecsta HS52", "195/55 R16", 64900, 9, False),
    ("Hankook", "Kinergy Eco 2", "185/60 R15", 55990, 11, False),
]

LLANTAS = [
    ("Enkei", "RPF1", '15x7 ET35 4x100', 94990, 8, True),
    ("Enkei", "PF05", '17x8 ET45 5x114.3', 168000, 4, False),
    ("OZ Racing", "Ultraleggera", '17x7.5 ET40 5x100', 214900, 2, True),
    ("OZ Racing", "Superturismo GT", '16x7 ET42 5x114.3', 152900, 6, False),
    ("Konig", "Hypergram", '18x8 ET43 5x112', 178500, 3, False),
    ("BBS", "CH-R", '19x8.5 ET32 5x120', 289900, 0, True),
    ("TSW", "Bathurst", '18x8.5 ET40 5x114.3', 165000, 5, False),
    ("Rotiform", "BLQ", '18x8.5 ET35 5x112', 199900, 4, False),
    ("Motegi", "MR143 CS8", '17x8 ET40 5x114.3', 121900, 10, False),
    ("Fondmetal", "9RR", '19x9 ET25 5x120', 245000, 2, False),
]


def _font(path: str, size: int):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def _text_centered(draw, cx, y, text, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    draw.text((cx - w / 2, y), text, font=font, fill=fill)


def _placeholder_neumatico(marca, medida) -> bytes:
    w, h = 1200, 900
    img = Image.new("RGB", (w, h), COL_BG)
    d = ImageDraw.Draw(img)
    cx, cy = w // 2, int(h * 0.40)

    # Neumático: banda negra + llanta al centro
    d.ellipse([cx - 300, cy - 300, cx + 300, cy + 300], fill=(18, 18, 18), outline=(40, 40, 40), width=3)
    d.ellipse([cx - 250, cy - 250, cx + 250, cy + 250], fill=COL_CARD)
    d.ellipse([cx - 150, cy - 150, cx + 150, cy + 150], fill=(35, 35, 35), outline=COL_GOLD, width=4)
    d.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], fill=(60, 60, 60))
    for i in range(5):
        import math

        ang = math.radians(i * 72 - 90)
        px, py = cx + 100 * math.cos(ang), cy + 100 * math.sin(ang)
        d.ellipse([px - 14, py - 14, px + 14, py + 14], fill=COL_CARD, outline=COL_GOLD, width=2)

    _text_centered(d, cx, int(h * 0.78), marca.upper(), _font(FONT_BLACK, 74), COL_OFFWHITE)
    _text_centered(d, cx, int(h * 0.885), medida, _font(FONT_BOLD, 42), COL_GOLD)
    d.text((26, 24), "IMAGEN REFERENCIAL", font=_font(FONT_BOLD, 24), fill=COL_MUTE)

    buf = BytesIO()
    img.save(buf, format="JPEG", quality=86, optimize=True)
    return buf.getvalue()


def _placeholder_llanta(marca, medida) -> bytes:
    import math

    w, h = 1200, 900
    img = Image.new("RGB", (w, h), COL_BG)
    d = ImageDraw.Draw(img)
    cx, cy = w // 2, int(h * 0.40)

    d.ellipse([cx - 290, cy - 290, cx + 290, cy + 290], fill=(16, 16, 16), outline=(40, 40, 40), width=3)
    d.ellipse([cx - 255, cy - 255, cx + 255, cy + 255], fill=COL_CARD, outline=COL_GOLD, width=4)
    # Rayos
    for i in range(5):
        ang = math.radians(i * 72 - 90)
        px, py = cx + 210 * math.cos(ang), cy + 210 * math.sin(ang)
        lx, ly = cx + 55 * math.cos(ang + 0.32), cy + 55 * math.sin(ang + 0.32)
        rx, ry = cx + 55 * math.cos(ang - 0.32), cy + 55 * math.sin(ang - 0.32)
        d.polygon([(px, py), (lx, ly), (rx, ry)], fill=(45, 45, 45), outline=COL_MUTE)
    d.ellipse([cx - 70, cy - 70, cx + 70, cy + 70], fill=(55, 55, 55), outline=COL_GOLD, width=3)
    d.ellipse([cx - 22, cy - 22, cx + 22, cy + 22], fill=COL_RED)

    _text_centered(d, cx, int(h * 0.78), marca.upper(), _font(FONT_BLACK, 74), COL_OFFWHITE)
    _text_centered(d, cx, int(h * 0.885), medida, _font(FONT_BOLD, 38), COL_GOLD)
    d.text((26, 24), "IMAGEN REFERENCIAL", font=_font(FONT_BOLD, 24), fill=COL_MUTE)

    buf = BytesIO()
    img.save(buf, format="JPEG", quality=86, optimize=True)
    return buf.getvalue()


class Command(BaseCommand):
    help = "Carga neumáticos y llantas de ejemplo (marcados [DEMO]) para simular producción."

    def add_arguments(self, parser):
        parser.add_argument(
            "--clear",
            action="store_true",
            help="Borra los productos demo existentes antes de crear.",
        )
        parser.add_argument(
            "--only-clear",
            action="store_true",
            help="Solo borra los productos demo y termina (requiere --clear).",
        )

    def handle(self, *args, **options):
        from catalog.models import Producto

        if options["clear"]:
            borrados, _ = Producto.objects.filter(descripcion__contains=DEMO_TAG).delete()
            self.stdout.write(self.style.WARNING(f"Borrados {borrados} objetos demo."))
            if options["only_clear"]:
                return

        random.seed(42)
        creados = 0

        def split_bodegas(total):
            """Reparte el stock total entre las dos bodegas de forma más o menos pareja."""
            b2 = total // 3
            return total - b2, b2

        for marca, nombre, medida, precio, stock, destacado in NEUMATICOS:
            b1, b2 = split_bodegas(stock)
            p = Producto(
                tipo=Producto.Tipo.NEUMATICO,
                nombre=nombre,
                marca=marca,
                medida=medida,
                precio=precio,
                stock_bodega1=b1,
                stock_bodega2=b2,
                destacado=destacado,
                activo=True,
                descripcion=(
                    f"{DEMO_TAG} Neumático {marca} {nombre} en medida {medida}. "
                    "Producto de ejemplo para pruebas del sitio."
                ),
            )
            p.imagen.save(
                f"demo-neumatico-{marca}-{medida}.jpg".replace(" ", "-").replace("/", "-").lower(),
                ContentFile(_placeholder_neumatico(marca, medida)),
                save=False,
            )
            p.save()
            creados += 1

        for marca, nombre, medida, precio, stock, destacado in LLANTAS:
            b1, b2 = split_bodegas(stock)
            p = Producto(
                tipo=Producto.Tipo.LLANTA,
                nombre=nombre,
                marca=marca,
                medida=medida,
                precio=precio,
                stock_bodega1=b1,
                stock_bodega2=b2,
                destacado=destacado,
                activo=True,
                descripcion=(
                    f"{DEMO_TAG} Llanta {marca} {nombre} en medida {medida}. "
                    "Producto de ejemplo para pruebas del sitio."
                ),
            )
            p.imagen.save(
                f"demo-llanta-{marca}-{medida}.jpg".replace(" ", "-").replace("/", "-").lower(),
                ContentFile(_placeholder_llanta(marca, medida)),
                save=False,
            )
            p.save()
            creados += 1

        # Deja algunos productos en oferta para poder ver la sección "Ofertas".
        en_oferta = 0
        for prod in Producto.objects.filter(descripcion__contains=DEMO_TAG).order_by("pk")[:5]:
            prod.precio_oferta = int(prod.precio * 0.82 // 1000 * 1000)  # ~18% off, redondeado
            prod.save(update_fields=["precio_oferta"])
            en_oferta += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Creados {creados} productos demo (marcados {DEMO_TAG}), {en_oferta} en oferta."
            )
        )
        self.stdout.write(
            "Para borrarlos: python manage.py seed_catalog --clear --only-clear"
        )
