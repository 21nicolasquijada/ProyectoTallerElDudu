from urllib.parse import quote

from django.conf import settings

SERVICIOS = [
    {
        "slug": "alineacion-3d",
        "nombre": "Alineación 3D",
        "imagen": "img/servicios/alineacion-3d.jpeg",
        "descripcion": (
            "Alineación computarizada para asegurar la correcta geometría de las ruedas."
        ),
        "descripcion_larga": (
            "Alineación computarizada para asegurar la correcta geometría de las ruedas y "
            "mejorar la estabilidad, conducción y desgaste de los neumáticos."
        ),
        "detalles": [
            "Alineación 3D",
            "Tecnología John Bean",
            "Corrección de ángulos de dirección",
            "Revisión de geometría",
        ],
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><path stroke-linecap="round" d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>',
    },
    {
        "slug": "balanceo-de-ruedas",
        "nombre": "Balanceo de ruedas",
        "imagen": "img/servicios/balanceo.jpg",
        "descripcion": (
            "Corrección del desequilibrio de las ruedas para reducir vibraciones."
        ),
        "descripcion_larga": (
            "Corrección del desequilibrio de las ruedas para reducir vibraciones y mejorar el "
            "comportamiento del vehículo."
        ),
        "detalles": [
            "Balanceo de ruedas",
            "Corrección de desequilibrios",
            "Revisión de vibraciones",
            "Balanceo después del montaje de neumáticos",
        ],
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M4 15a8 8 0 1 1 16 0"/><path stroke-linecap="round" d="M12 15l4-4"/><circle cx="12" cy="15" r="1"/></svg>',
    },
    {
        "slug": "simulador-de-chasis",
        "nombre": "Simulador de chasis",
        "imagen": "img/servicios/simulador-de-chasis.jpg",
        "descripcion": (
            "Evaluación de los componentes del vehículo mediante un simulador de chasis."
        ),
        "descripcion_larga": (
            "Evaluación de los componentes del vehículo mediante un simulador de chasis, "
            "permitiendo detectar problemas que pueden manifestarse durante la conducción."
        ),
        "detalles": [
            "Detección de holguras",
            "Detección de ruidos",
            "Evaluación de componentes de suspensión",
            "Revisión del tren delantero",
        ],
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><rect x="3" y="15" width="18" height="3" rx="1"/><path stroke-linecap="round" stroke-linejoin="round" d="M6 15V9a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v6"/><path stroke-linecap="round" d="M9 8V5.5M15 8V5.5"/><circle cx="7" cy="20" r="1.3"/><circle cx="17" cy="20" r="1.3"/></svg>',
    },
    {
        "slug": "tren-delantero-y-trasero",
        "nombre": "Mantención de tren delantero y trasero",
        "imagen": "img/servicios/tren-delantero-y-trasero.jpg",
        "descripcion": (
            "Revisión, reparación y reemplazo de componentes de suspensión y dirección."
        ),
        "descripcion_larga": (
            "Revisión, reparación y reemplazo de componentes de suspensión y dirección del "
            "tren delantero y trasero."
        ),
        "detalles": [
            "Diagnóstico de suspensión",
            "Cambio de bandejas",
            "Terminales de dirección",
            "Axiales de dirección",
            "Amortiguadores",
            "Bieletas",
            "Bujes de barra estabilizadora",
            "Cremallera de dirección",
            "Homocinéticas",
            "Rodamientos de masa",
        ],
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M3 13l1.5-4.5A2 2 0 0 1 6.4 7h11.2a2 2 0 0 1 1.9 1.5L21 13"/><path stroke-linecap="round" stroke-linejoin="round" d="M3 13h18v3a1 1 0 0 1-1 1h-1a1 1 0 0 1-1-1v-1H6v1a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1v-3Z"/><circle cx="7" cy="17" r="1.5"/><circle cx="17" cy="17" r="1.5"/></svg>',
    },
    {
        "slug": "frenos",
        "nombre": "Frenos",
        "imagen": "img/servicios/frenos.jpg",
        "descripcion": (
            "Mantención y reparación del sistema de frenos para una frenada segura y eficiente."
        ),
        "descripcion_larga": (
            "Mantención y reparación del sistema de frenos para garantizar una frenada segura "
            "y eficiente."
        ),
        "detalles": [
            "Diagnóstico de frenos",
            "Mantención de frenos",
            "Revisión de componentes",
            "Reemplazo de componentes",
        ],
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><circle cx="12" cy="6" r=".6" fill="currentColor" stroke="none"/><circle cx="12" cy="18" r=".6" fill="currentColor" stroke="none"/><circle cx="6" cy="12" r=".6" fill="currentColor" stroke="none"/><circle cx="18" cy="12" r=".6" fill="currentColor" stroke="none"/></svg>',
    },
    {
        "slug": "vulcanizacion",
        "nombre": "Vulcanización",
        "imagen": "img/servicios/vulcanizacion.jpg",
        "descripcion": (
            "Servicios relacionados con la reparación y mantenimiento de neumáticos."
        ),
        "descripcion_larga": (
            "Servicios relacionados con la reparación y mantenimiento de neumáticos: "
            "reparación, vulcanización, montaje y desmontaje, además de venta de neumáticos nuevos."
        ),
        "detalles": [
            "Reparación de neumáticos",
            "Vulcanización",
            "Montaje de neumáticos",
            "Desmontaje de neumáticos",
            "Neumáticos nuevos",
        ],
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 22c4 0 6-2.5 6-6 0-3-2-4.5-3-7-1 1.5-1.5 2.5-1.5 3.5C13.5 10 12 8 12 5c-3 2-5 5-5 9 0 3.5 2 8 5 8Z"/></svg>',
    },
    {
        "slug": "diagnostico",
        "nombre": "Diagnóstico",
        "imagen": "img/servicios/diagnostico.jpeg",
        "descripcion": (
            "Evaluación del vehículo para detectar fallas, desgaste o problemas mecánicos."
        ),
        "descripcion_larga": (
            "Evaluación del vehículo para detectar fallas, desgaste o problemas mecánicos."
        ),
        "detalles": [
            "Diagnóstico general",
            "Diagnóstico de suspensión",
            "Diagnóstico de dirección",
            "Diagnóstico de tren delantero y trasero",
            "Detección de ruidos y holguras",
        ],
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><circle cx="10.5" cy="10.5" r="6.5"/><path stroke-linecap="round" d="m20 20-4.35-4.35"/></svg>',
    },
    {
        "slug": "soportes-de-motor",
        "nombre": "Soportes y componentes de motor",
        "imagen": "img/servicios/soportes-de-motor.jpg",
        "descripcion": (
            "Revisión y cambio de soportes de motor y detección de vibraciones anormales."
        ),
        "descripcion_larga": (
            "Revisión y cambio de soportes de motor y componentes asociados, y detección de "
            "vibraciones anormales que se transmiten al habitáculo."
        ),
        "detalles": [
            "Revisión de soportes de motor",
            "Cambio de soportes de motor",
            "Detección de vibraciones anormales",
        ],
        "icono": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" class="h-6 w-6 fill-none stroke-current" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M5 10h3l2-2h5l1 2h3v6H5z"/><path stroke-linecap="round" stroke-linejoin="round" d="M8 16v2M16 16v2M12 8V5M10 5h4"/></svg>',
    },
]

# Datos de ejemplo pendientes de reemplazo: el cliente todavía no entregó las
# direcciones, horarios ni teléfonos reales de cada taller, solo las fotos.
TALLERES = [
    {
        "slug": "centro",
        "nombre": "Taller El Dudu — Centro",
        "imagen": "img/talleres/taller-grande.jpeg",
        "direccion": "Arturo Godoy 115, Paradero 5½",
        "ciudad": "Viña del Mar",
        "region": "Valparaíso",
        "pais": "Chile",
        "telefono_whatsapp": "56977052009",
        "horario": [
            ("Lunes a viernes", "09:00 – 18:30"),
            ("Sábado", "09:30 – 14:00"),
            ("Domingo", "Cerrado"),
        ],
    },
    {
        "slug": "reñaca",
        "nombre": "Taller El Dudu — Reñaca",
        "imagen": "img/talleres/taller-pequeno.jpeg",
        "direccion": "Av. Borgoño 21.500",
        "ciudad": "Viña del Mar",
        "region": "Valparaíso",
        "pais": "Chile",
        "telefono_whatsapp": "56977052010",
        "horario": [
            ("Lunes a viernes", "10:00 – 19:00"),
            ("Sábado", "10:00 – 13:30"),
            ("Domingo", "Cerrado"),
        ],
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
        "SOCIAL": settings.SOCIAL,
        "WHATSAPP_URL": whatsapp_url,
        "SERVICIOS": SERVICIOS,
        "TALLERES": TALLERES,
    }
