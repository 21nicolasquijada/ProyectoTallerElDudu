from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        # Let Pillow decode HEIC/HEIF photos straight from iPhone cameras.
        import pillow_heif

        pillow_heif.register_heif_opener()

        # Avisar al taller por WhatsApp cuando entra una cita nueva.
        from django.db import transaction
        from django.db.models.signals import post_save

        from .models import Cita
        from .notifications import notificar_cita

        def _cita_creada(sender, instance, created, **kwargs):
            if created:
                transaction.on_commit(lambda: notificar_cita(instance))

        post_save.connect(
            _cita_creada, sender=Cita, dispatch_uid="core.cita_aviso_whatsapp"
        )
