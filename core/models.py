from io import BytesIO

from django.core.files.base import ContentFile
from django.core.validators import RegexValidator
from django.db import models
from PIL import Image, ImageOps

MAX_IMAGE_DIMENSION = 1600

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
        if self.imagen:
            self._compress_imagen()
        super().save(*args, **kwargs)

    def _compress_imagen(self):
        """Reduce fotos de cámara de teléfono para que el sitio cargue rápido.

        Es idempotente: una imagen que ya está dentro de MAX_IMAGE_DIMENSION se
        deja intacta en vez de re-codificarla.
        """
        self.imagen.open()
        img = Image.open(self.imagen)
        if img.width <= MAX_IMAGE_DIMENSION and img.height <= MAX_IMAGE_DIMENSION:
            self.imagen.seek(0)
            return

        img = ImageOps.exif_transpose(img).convert("RGB")
        img.thumbnail((MAX_IMAGE_DIMENSION, MAX_IMAGE_DIMENSION), Image.LANCZOS)

        buffer = BytesIO()
        img.save(buffer, format="JPEG", quality=85, optimize=True)
        name = self.imagen.name.rsplit(".", 1)[0] + ".jpg"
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
    """Solicitud de hora de un cliente. La confirma el taller a mano desde el
    panel y avisa al cliente por teléfono o WhatsApp."""

    class Estado(models.TextChoices):
        PENDIENTE = "PENDIENTE", "Pendiente"
        CONFIRMADA = "CONFIRMADA", "Confirmada"
        CANCELADA = "CANCELADA", "Cancelada"

    nombre = models.CharField("Nombre", max_length=120)
    telefono = models.CharField("Teléfono", max_length=20, validators=[telefono_validator])
    servicio = models.CharField("Servicio", max_length=120)
    fecha = models.DateField("Fecha")
    hora = models.TimeField("Hora")
    descripcion = models.TextField("Descripción del problema", blank=True)
    estado = models.CharField(
        max_length=12, choices=Estado.choices, default=Estado.PENDIENTE, db_index=True
    )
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
