"""Excepciones del dominio de autenticación."""

class AuthError(Exception):
    """Excepción base para errores de autenticación."""
    pass

class IncorrectPasswordError(AuthError):
    """La contraseña es incorrecta."""
    pass


class InvalidGoogleTokenError(AuthError):
    """El ID token de Google es inválido, expiró o no pudo verificarse."""
    pass
