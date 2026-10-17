"""Excepciones del dominio de usuarios."""

class UserError(Exception):
    """Clase base para errores relacionados con usuarios."""
    pass

class EmailAlreadyExistsError(UserError):
    """Excepción lanzada cuando se intenta registrar un usuario con un email que ya existe."""
    pass

class UserNotFoundError(UserError):
    """Excepción lanzada cuando un usuario no es encontrado en la base de datos."""
    pass

class UserBlockedError(UserError):
    """Excepción lanzada cuando un usuario está bloqueado."""
    pass

class UserIsNotAdminError(UserError):
    """Excepción lanzada cuando un usuario no posee rol administrador."""
    pass

class AdminCannotUseApiError(UserError):
    """Excepción lanzada cuando un administrador intenta iniciar sesión por la API."""
    pass