from urllib.parse import quote

from django.conf import settings

SERVICIOS = [
    {
        "nombre": "Alineación 3D",
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><path stroke-linecap="round" d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>',
    },
    {
        "nombre": "Vulcanización",
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 22c4 0 6-2.5 6-6 0-3-2-4.5-3-7-1 1.5-1.5 2.5-1.5 3.5C13.5 10 12 8 12 5c-3 2-5 5-5 9 0 3.5 2 8 5 8Z"/></svg>',
    },
    {
        "nombre": "Balanceo",
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M4 15a8 8 0 1 1 16 0"/><path stroke-linecap="round" d="M12 15l4-4"/><circle cx="12" cy="15" r="1"/></svg>',
    },
    {
        "nombre": "Diagnóstico",
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><circle cx="10.5" cy="10.5" r="6.5"/><path stroke-linecap="round" d="m20 20-4.35-4.35"/></svg>',
    },
    {
        "nombre": "Frenos",
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><circle cx="12" cy="6" r=".6" fill="currentColor" stroke="none"/><circle cx="12" cy="18" r=".6" fill="currentColor" stroke="none"/><circle cx="6" cy="12" r=".6" fill="currentColor" stroke="none"/><circle cx="18" cy="12" r=".6" fill="currentColor" stroke="none"/></svg>',
    },
    {
        "nombre": "Cambio tren delantero y trasero",
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M3 13l1.5-4.5A2 2 0 0 1 6.4 7h11.2a2 2 0 0 1 1.9 1.5L21 13"/><path stroke-linecap="round" stroke-linejoin="round" d="M3 13h18v3a1 1 0 0 1-1 1h-1a1 1 0 0 1-1-1v-1H6v1a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-3Z"/><circle cx="7" cy="17" r="1.5"/><circle cx="17" cy="17" r="1.5"/></svg>',
    },
    {
        "nombre": "Cambio de aceite",
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 3s6 7 6 11.5a6 6 0 0 1-12 0C6 10 12 3 12 3Z"/></svg>',
    },
]


def site_context(request):
    """Expose site-wide business info (WhatsApp, address, name) to every template."""
    business = settings.BUSINESS
    whatsapp_url = (
        f"https://wa.me/{business['telefono_whatsapp']}"
        f"?text={quote(business['whatsapp_mensaje'])}"
    )
    return {
        "SITE_NAME": settings.SITE_NAME,
        "SITE_SCHEME": settings.SITE_SCHEME,
        "SITE_DOMAIN": settings.SITE_DOMAIN,
        "BUSINESS": business,
        "WHATSAPP_URL": whatsapp_url,
        "SERVICIOS": SERVICIOS,
    }
