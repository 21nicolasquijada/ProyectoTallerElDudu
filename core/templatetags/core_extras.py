import json
from urllib.parse import quote

from django import template
from django.conf import settings
from django.templatetags.static import static
from django.utils.safestring import mark_safe

from core.horario import opening_hours_spec

register = template.Library()


@register.filter
def clp(value):
    """Formatea un entero como pesos chilenos: 150000 -> '$150.000'."""
    try:
        value = int(value)
    except (TypeError, ValueError):
        return value
    return f"${value:,}".replace(",", ".")


# ---------------------------------------------------------------------------
# Datos estructurados (JSON-LD)
#
# Se arman en Python y se serializan con json.dumps en vez de escribir el JSON
# a mano en la plantilla: así no hay comas sueltas ni comillas sin escapar.
# ---------------------------------------------------------------------------


def _base_url() -> str:
    return f"{settings.SITE_SCHEME}://{settings.SITE_DOMAIN}"


def _business_id() -> str:
    return f"{_base_url()}/#localbusiness"


def _abs_static(path: str) -> str:
    return f"{_base_url()}{static(path)}"


def _maps_url() -> str:
    b = settings.BUSINESS
    query = f"{b['direccion']}, {b['ciudad']}, {b['pais']}"
    return "https://www.google.com/maps?q=" + quote(query)


def _jsonld(payload: dict) -> str:
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    return mark_safe(f'<script type="application/ld+json">{data}</script>')


@register.simple_tag
def localbusiness_jsonld():
    """LocalBusiness del taller: dirección, geo, horario, redes y zonas."""
    b = settings.BUSINESS
    s = settings.SOCIAL
    payload = {
        "@context": "https://schema.org",
        "@type": ["AutoPartsStore", "TireShop", "AutoRepair"],
        "@id": _business_id(),
        "name": b["nombre"],
        "description": b["descripcion"],
        "url": _base_url() + "/",
        "telephone": f"+{b['telefono_whatsapp']}",
        "priceRange": "$$",
        "currenciesAccepted": "CLP",
        "knowsLanguage": "es",
        "image": [_abs_static("img/og-image.jpg")],
        "logo": _abs_static("img/logo.webp"),
        "address": {
            "@type": "PostalAddress",
            "streetAddress": b["direccion"],
            "addressLocality": b["ciudad"],
            "addressRegion": b["region"],
            "addressCountry": b["pais_codigo"],
        },
        "geo": {
            "@type": "GeoCoordinates",
            "latitude": float(b["lat"]),
            "longitude": float(b["lng"]),
        },
        "hasMap": _maps_url(),
        "openingHoursSpecification": opening_hours_spec(),
        "areaServed": [
            {"@type": "City", "name": zona} for zona in b["zonas"]
        ],
        "sameAs": [s["facebook_url"], s["instagram_url"]],
    }
    return _jsonld(payload)


@register.simple_tag
def website_jsonld():
    payload = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": f"{_base_url()}/#website",
        "url": _base_url() + "/",
        "name": settings.SITE_NAME,
        "inLanguage": "es-CL",
        "publisher": {"@id": _business_id()},
    }
    return _jsonld(payload)


@register.simple_tag
def servicios_jsonld():
    """Lista de servicios del taller como ItemList de Service."""
    from core.context_processors import SERVICIOS

    b = settings.BUSINESS
    items = []
    for i, sv in enumerate(SERVICIOS, start=1):
        items.append(
            {
                "@type": "ListItem",
                "position": i,
                "item": {
                    "@type": "Service",
                    "name": sv["nombre"],
                    "description": sv.get("descripcion_larga") or sv["descripcion"],
                    "serviceType": sv["nombre"],
                    "provider": {"@id": _business_id()},
                    "areaServed": [
                        {"@type": "City", "name": zona} for zona in b["zonas"]
                    ],
                },
            }
        )
    payload = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": f"Servicios de {settings.SITE_NAME}",
        "itemListElement": items,
    }
    return _jsonld(payload)


@register.simple_tag
def breadcrumb_jsonld(pagina, ruta):
    """BreadcrumbList Inicio → página actual. `ruta` es el path (request.path)."""
    payload = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Inicio",
                "item": _base_url() + "/",
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": pagina,
                "item": _base_url() + ruta,
            },
        ],
    }
    return _jsonld(payload)
