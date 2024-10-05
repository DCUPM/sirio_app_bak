import logging
from .models import LogEntry
from django.apps import apps


class DatabaseLogHandler(logging.Handler):
    def emit(self, record):
        if apps.ready:  # Ensure that apps are loaded before logging
            from .models import LogEntry  # Import here to avoid import errors

            level = record.levelname
            message = record.getMessage()
            user = getattr(record, 'user', None)
            object_type = getattr(record, 'object_type', None)
            object_id = getattr(record, 'object_id', None)
            action = getattr(record, 'action', None)
            view_name = getattr(record, 'view_name', None)
            stack_trace = getattr(record, 'stack_trace', None)

            # Map the log level to the model's LevelChoices
            level_mapping = {
                'INFO': LogEntry.LevelChoices.INFO,
                'ERROR': LogEntry.LevelChoices.ERROR,
            }

            # Create log entry with available data
            LogEntry.objects.create(
                level=level_mapping.get(level, LogEntry.LevelChoices.INFO),
                message=message,
                user=user,
                object_type=object_type,
                object_id=object_id,
                action=action,
                view_name=view_name,
                stack_trace=stack_trace
            )


def configure_logging():
    logging.config.dictConfig({
        'version': 1,
        'disable_existing_loggers': False,
        'formatters': {
            'verbose': {
                'format': '{levelname} {asctime} {module} {message}',
                'style': '{',
            },
            'simple': {
                'format': '{levelname} {message}',
                'style': '{',
            },
        },
        'handlers': {
            'console': {
                'level': 'DEBUG',
                'class': 'logging.StreamHandler',
                'formatter': 'simple',
            },
            'info_db': {
                'level': 'INFO',
                'class': 'user_app.custom_logging.DatabaseLogHandler',
            },
            'error_db': {
                'level': 'ERROR',
                'class': 'user_app.custom_logging.DatabaseLogHandler',
            },
        },
        'loggers': {
            'django': {
                'handlers': ['console'],
                'level': 'INFO',
                'propagate': True,
            },
            'info_logger': {
                'handlers': ['info_db'],
                'level': 'INFO',
                'propagate': False,
            },
            'error_logger': {
                'handlers': ['error_db'],
                'level': 'ERROR',
                'propagate': False,
            },
        },
    })
