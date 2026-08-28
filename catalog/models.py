from io import BytesIO

from django.core.files.base import ContentFile
from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from PIL import Image, ImageOps

MAX_IMAGE_DIMENSION = 1600


class Producto(models.Model):
    class Tipo(models.TextChoices):
        NEUMATICO = "NEUMATICO", "Neumático"
        LLANTA = "LLANTA", "Llanta"

    tipo = models.CharField(max_length=12, choices=Tipo.choices, db_index=True)
    nombre = models.CharField(max_length=150)
    slug = models.SlugField(max_length=170, unique=True, blank=True)
    marca = models.CharField(max_length=80, db_index=True)
    medida = models.CharField(
        max_length=80,
        help_text="Ej: 195/65 R15 (neumático) · 17x7 ET40 5x114.3 (llanta)",
    )
    precio = models.PositiveIntegerField(help_text="Precio en CLP, sin decimales")
    precio_oferta = models.PositiveIntegerField(
        "Precio de oferta",
        null=True,
        blank=True,
        help_text=(
            "Precio rebajado en CLP. Si se completa y es menor al precio normal, el "
            'producto aparece en oferta en el sitio y en la sección "Ofertas" del inicio.'
        ),
    )
    stock_bodega1 = models.PositiveIntegerField(
        "Stock en bodega 1",
        default=0,
        help_text="Unidades disponibles en la bodega 1 (uso interno, no se muestra en la web).",
    )
    stock_bodega2 = models.PositiveIntegerField(
        "Stock en bodega 2",
        default=0,
        help_text="Unidades disponibles en la bodega 2 (uso interno, no se muestra en la web).",
    )
    stock = models.PositiveIntegerField(
        "Stock total",
        default=0,
        editable=False,
        help_text="Suma de las dos bodegas. Se calcula solo al guardar.",
    )
    descripcion = models.TextField(blank=True)
    imagen = models.ImageField(upload_to="productos/%Y/%m/")
    destacado = models.BooleanField(
        default=False, help_text="Se muestra en la página de inicio"
    )
    activo = models.BooleanField(
        default=True, help_text="Visible en el catálogo público"
    )
    creado = models.DateTimeField(auto_now_add=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-destacado", "-creado"]
        indexes = [models.Index(fields=["tipo", "activo"])]

    def __str__(self):
        return f"{self.get_tipo_display()} {self.nombre} {self.medida}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = self._generate_unique_slug()
        self.stock = (self.stock_bodega1 or 0) + (self.stock_bodega2 or 0)
        if self.imagen:
            self._compress_imagen()
        super().save(*args, **kwargs)

    def _compress_imagen(self):
        """Downscale phone-camera photos so the public catalog stays fast.

        Runs on every save, but is idempotent: an image already within
        MAX_IMAGE_DIMENSION is left untouched instead of being re-encoded.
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

    def _generate_unique_slug(self):
        base = slugify(f"{self.nombre}-{self.marca}-{self.medida}")[:150]
        slug = base
        i = 1
        while Producto.objects.filter(slug=slug).exclude(pk=self.pk).exists():
            i += 1
            slug = f"{base}-{i}"
        return slug

    def get_absolute_url(self):
        return reverse("catalog:detail", kwargs={"slug": self.slug})

    @property
    def en_stock(self):
        return self.stock > 0

    @property
    def en_oferta(self):
        return self.precio_oferta is not None and 0 < self.precio_oferta < self.precio

    @property
    def precio_actual(self):
        """Precio que se cobra: el de oferta si corresponde, si no el normal."""
        return self.precio_oferta if self.en_oferta else self.precio

    @property
    def descuento_pct(self):
        """Porcentaje de descuento redondeado, o 0 si no está en oferta."""
        if not self.en_oferta:
            return 0
        return round((self.precio - self.precio_oferta) / self.precio * 100)
