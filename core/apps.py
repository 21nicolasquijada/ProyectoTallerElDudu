from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core'

    def ready(self):
        # Let Pillow decode HEIC/HEIF photos straight from iPhone cameras.
        import pillow_heif

        pillow_heif.register_heif_opener()
