"""Excepciones del dominio de autenticación."""

class AuthError(Exception):
    """Excepción base para errores de autenticación."""
    pass

class IncorrectPasswordError(AuthError):
    """La contraseña es incorrecta."""
    pass