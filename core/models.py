from io import BytesIO

from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from django.core.validators import RegexValidator
from django.db import models
from PIL import Image, ImageOps

# Lado máximo (px) al que se reescala una foto de oferta. El card se muestra a
# ~400px de ancho, así que 1280 cubre pantallas retina con margen de sobra.
MAX_IMAGE_DIMENSION = 1280

# Calidad WebP para las fotos de ofertas (0-100). 80 es visualmente indistinguible
# de la original en fotos y pesa ~30% menos que un JPEG equivalente.
WEBP_QUALITY = 80

telefono_validator = RegexValidator(
    regex=r"^\+?[0-9()\-\s]{8,20}$",
    message="Ingresa un teléfono válido (por ejemplo +56 9 1234 5678).",
)


class Oferta(models.Model):
    """Oferta puntual de un producto (neumático o llanta).

    No está ligada a un catálogo: el cliente carga cada oferta a mano desde el
    panel con su foto, precio y descripción. Es lo único que se administra
    dinámicamente en el sitio.
    """

    class Tipo(models.TextChoices):
        NEUMATICO = "NEUMATICO", "Neumático"
        LLANTA = "LLANTA", "Llanta"

    tipo = models.CharField(
        "Tipo de producto", max_length=12, choices=Tipo.choices, db_index=True
    )
    titulo = models.CharField(
        "Título",
        max_length=150,
        help_text="Ej: Neumático Michelin Primacy 4 195/65 R15",
    )
    detalle = models.CharField(
        "Detalle corto",
        max_length=200,
        blank=True,
        help_text="Marca, medida u otra info breve. Opcional.",
    )
    descripcion = models.TextField(
        "Descripción",
        blank=True,
        help_text="Texto más largo para explicar la oferta. Opcional.",
    )
    precio_normal = models.PositiveIntegerField(
        "Precio normal (CLP)",
        null=True,
        blank=True,
        help_text="Opcional. Si se completa, se muestra tachado junto al precio de oferta.",
    )
    precio_oferta = models.PositiveIntegerField("Precio de oferta (CLP)")
    imagen = models.ImageField(upload_to="ofertas/%Y/%m/")
    activa = models.BooleanField(
        "Visible en el sitio",
        default=True,
        help_text="Si se desmarca, la oferta deja de aparecer en el inicio.",
    )
    orden = models.PositiveIntegerField(
        "Orden",
        default=0,
        help_text="El número más bajo aparece primero.",
    )
    creada = models.DateTimeField(auto_now_add=True)
    actualizada = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "oferta"
        verbose_name_plural = "ofertas"
        ordering = ["orden", "-creada"]

    def __str__(self):
        return self.titulo

    def save(self, *args, **kwargs):
        if self.imagen and self._imagen_necesita_proceso():
            self._optimizar_imagen()
        super().save(*args, **kwargs)

    def _imagen_necesita_proceso(self) -> bool:
        """True solo cuando hay una foto nueva que optimizar.

        Se procesa si la subida viene del formulario (``UploadedFile``) o si el
        archivo guardado todavía no está en WebP (p. ej. datos antiguos). Guardar
        la oferta para togglear ``activa`` no vuelve a tocar la imagen.
        """
        archivo = getattr(self.imagen, "file", None)
        if isinstance(archivo, UploadedFile):
            return True
        return not self.imagen.name.lower().endswith(".webp")

    def _optimizar_imagen(self):
        """Normaliza y comprime la foto: corrige la orientación EXIF, la reescala
        a MAX_IMAGE_DIMENSION y la reencoda como WebP para que el sitio cargue
        rápido. La foto original (JPEG/PNG/HEIC) se descarta."""
        self.imagen.open()
        img = ImageOps.exif_transpose(Image.open(self.imagen)).convert("RGB")
        img.thumbnail((MAX_IMAGE_DIMENSION, MAX_IMAGE_DIMENSION), Image.LANCZOS)

        buffer = BytesIO()
        img.save(buffer, format="WEBP", quality=WEBP_QUALITY, method=6)
        # FileField.save() aplica upload_to sobre el basename, así que basta con
        # cambiarle la extensión al nombre actual.
        name = self.imagen.name.rsplit(".", 1)[0] + ".webp"
        self.imagen.save(name, ContentFile(buffer.getvalue()), save=False)

    @property
    def tiene_precio_normal(self):
        return bool(self.precio_normal and self.precio_normal > self.precio_oferta)

    @property
    def descuento_pct(self):
        """Porcentaje de descuento redondeado, o 0 si no hay precio normal válido."""
        if not self.tiene_precio_normal:
            return 0
        return round(
            (self.precio_normal - self.precio_oferta) / self.precio_normal * 100
        )


class Cita(models.Model):
    """Solicitud de hora de un cliente. El taller la ve en el panel y avisa al
    cliente por teléfono o WhatsApp."""

    nombre = models.CharField("Nombre", max_length=120)
    telefono = models.CharField("Teléfono", max_length=20, validators=[telefono_validator])
    servicio = models.CharField("Servicio", max_length=120)
    fecha = models.DateField("Fecha")
    hora = models.TimeField("Hora")
    descripcion = models.TextField("Descripción del problema", blank=True)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "cita"
        verbose_name_plural = "citas"
        ordering = ["fecha", "hora"]
        indexes = [models.Index(fields=["fecha", "hora"])]

    def __str__(self):
        return f"{self.nombre} — {self.fecha:%d/%m/%Y} {self._hora_hhmm}"

    @property
    def _hora_hhmm(self) -> str:
        """Hora como 'HH:MM', tolerando que venga como time o como str."""
        if hasattr(self.hora, "strftime"):
            return self.hora.strftime("%H:%M")
        return str(self.hora)[:5]

    @property
    def cuando(self):
        return f"{self.fecha:%d/%m/%Y} a las {self._hora_hhmm}"
