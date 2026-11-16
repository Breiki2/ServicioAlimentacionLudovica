"""Validaciones de entrada compartidas por la autenticación."""


def validar_credenciales(datos):
    """Exige un objeto con email y contraseña de texto, sin lanzar excepciones."""
    if not isinstance(datos, dict):
        return {}, {"general": "El cuerpo debe ser un objeto JSON."}
    errores = {}
    email = datos.get("email")
    password = datos.get("password")
    if not isinstance(email, str) or not email.strip() or len(email) > 255:
        errores["email"] = "Ingresá un correo electrónico válido."
    if not isinstance(password, str) or not password:
        errores["password"] = "La contraseña es obligatoria y debe ser texto."
    elif len(password.encode("utf-8")) > 72:
        errores["password"] = "La contraseña no puede superar los 72 bytes."
    return {
        "email": email.strip().lower() if isinstance(email, str) else "",
        "password": password,
    }, errores


def validar_credencial_google(datos):
    """Exige un objeto JSON con el campo 'credential' (ID token de Google)."""
    if not isinstance(datos, dict):
        return {}, {"general": "El cuerpo debe ser un objeto JSON."}
    credential = datos.get("credential")
    if (
        not isinstance(credential, str)
        or not credential.strip()
        or len(credential) > 4096
    ):
        return {}, {"credential": "El token de Google es obligatorio."}
    return {"credential": credential.strip()}, {}
