"""Aviso por WhatsApp al taller cuando entra una nueva cita.

Proveedor por defecto: CallMeBot (https://www.callmebot.com/blog/free-api-whatsapp-messages/),
gratuito y sin cuenta. El WhatsApp del taller debe activarlo una vez enviando el
mensaje de autorización al número de CallMeBot; este responde con una API key que
va en `WHATSAPP_NOTIFY["callmebot_apikey"]`.

El envío se hace en un hilo aparte y nunca interrumpe el guardado de la cita:
si algo falla, solo queda registrado en el log.
"""

import logging
import threading
import urllib.parse
import urllib.request

from django.conf import settings

logger = logging.getLogger(__name__)

CALLMEBOT_URL = "https://api.callmebot.com/whatsapp.php"


def _solo_digitos(valor) -> str:
    return "".join(c for c in str(valor) if c.isdigit())


def construir_mensaje(cita) -> str:
    lineas = [
        f"Nueva hora agendada — {settings.SITE_NAME}",
        "",
        f"Cliente: {cita.nombre}",
        f"Teléfono: {cita.telefono}",
        f"Servicio: {cita.servicio}",
        f"Cuándo: {cita.cuando}",
    ]
    if cita.descripcion:
        lineas += ["", f"Problema: {cita.descripcion}"]
    lineas += [
        "",
        f"Gestiónala en {settings.SITE_SCHEME}://{settings.SITE_DOMAIN}/panel/citas/",
    ]
    return "\n".join(lineas)


def _enviar_callmebot(texto: str, cfg: dict) -> None:
    phone = _solo_digitos(cfg.get("callmebot_phone") or settings.BUSINESS["telefono_whatsapp"])
    apikey = cfg.get("callmebot_apikey", "")
    if not phone or not apikey:
        logger.warning(
            "Aviso WhatsApp: falta callmebot_phone o callmebot_apikey; no se envía."
        )
        return

    url = CALLMEBOT_URL + "?" + urllib.parse.urlencode(
        {"phone": phone, "text": texto, "apikey": apikey}
    )
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:  # noqa: S310 (URL fija)
            cuerpo = resp.read().decode("utf-8", "replace")
            estado = resp.status
    except Exception:
        logger.exception("Aviso WhatsApp: error al llamar a CallMeBot.")
        return

    resumen = " ".join(cuerpo.split())[:300]
    if any(t in cuerpo.lower() for t in ("queued", "message sent", "processed")):
        logger.info("Aviso WhatsApp enviado. CallMeBot: %s", resumen)
    else:
        logger.warning("Aviso WhatsApp: respuesta inesperada de CallMeBot (HTTP %s): %s", estado, resumen)


def notificar_cita(cita) -> None:
    """Envía (en segundo plano) el aviso de una nueva cita al taller.

    Segura de llamar siempre: si la notificación está desactivada o el proveedor
    es desconocido, solo escribe en el log y retorna.
    """
    cfg = getattr(settings, "WHATSAPP_NOTIFY", None) or {}

    if not cfg.get("enabled"):
        logger.info(
            "Aviso WhatsApp desactivado. Mensaje que se enviaría:\n%s",
            construir_mensaje(cita),
        )
        return

    provider = cfg.get("provider", "callmebot")
    texto = construir_mensaje(cita)

    if provider == "callmebot":
        threading.Thread(
            target=_enviar_callmebot, args=(texto, cfg), daemon=True
        ).start()
    else:
        logger.error("Aviso WhatsApp: proveedor no soportado %r.", provider)
