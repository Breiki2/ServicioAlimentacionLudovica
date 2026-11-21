"""Servicios de autenticación: login, contraseñas y tokens de la API."""

from datetime import datetime, timedelta, timezone
import uuid

import bcrypt
from core.auth.exceptions import (
    IncorrectPasswordError,
    InvalidGoogleTokenError,
)
from core.auth.queries import token_esta_revocado
from core.constants import ROL_ADMINISTRADOR, ROL_JEFE_SERVICIO
from core.database import db
from core.models.token_revocado import TokenRevocado
from core.models.user import User
from core.sectores.queries import get_sector_by_id
from core.users.exceptions import (
    AdminCannotUseApiError,
    UserBlockedError,
    UserIsNotAdminError,
    UserNotFoundError,
)
from core.users.queries import (
    find_sector_id_by_user_id,
    find_user_by_email,
    find_user_by_id,
)
from google.auth.exceptions import GoogleAuthError
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token
import jwt
from sqlalchemy.exc import IntegrityError

GOOGLE_ISSUERS = ("https://accounts.google.com", "accounts.google.com")
_google_request = google_requests.Request()


def _autenticar(email: str, password: str) -> User:
    """
    Autentica a un usuario verificando su email y contraseña.
    Args:
        email (str): El email del usuario.
        password (str): La contraseña proporcionada por el usuario.
    Returns:
        User: La instancia del usuario si la autenticación es exitosa.
    Raises:
        UserNotFoundError: Si el email ingresado no se encuentra registrado en la base de datos.
        IncorrectPasswordError: Si la contraseña es incorrecta.
    """

    user = find_user_by_email(email.strip().lower())

    if not user:
        raise UserNotFoundError(f"El usuario con email {email} no existe.")

    if not _check_password(password, user.password_hash):
        raise IncorrectPasswordError(f"La contraseña es incorrecta.")

    return user


def autenticar_api(email: str, password: str) -> User:
    """Autentica a un usuario para la API operativa.
    Verifica credenciales, que el usuario no esté bloqueado
    y que tenga un rol operativo habilitado
    para la API (no permite administradores).
    Raises:
        UserBlockedError: Si las credenciales son válidas pero el usuario está bloqueado.
        AdminCannotUseApiError: Si el usuario tiene rol Administrador.
    """
    user = _autenticar(email, password)

    if not user.activo:
        raise UserBlockedError(f"El usuario con email {email} está bloqueado.")

    if user.rol.nombre == ROL_ADMINISTRADOR:
        raise AdminCannotUseApiError(
            "Los administradores deben acceder desde el panel de administración."
        )
    return user


def autenticar_google_api(id_token: str, client_id: str) -> User:
    """Autentica a un usuario verificando el ID token de Google Identity Services.

    Verifica firma, emisor, audiencia y expiración con google-auth, toma el
    email exclusivamente del payload verificado, no crea usuarios nuevos y aplica
    las reglas de bloqueo y rol operativo.
    """
    if not isinstance(client_id, str) or not client_id.strip():
        raise InvalidGoogleTokenError(
            "GOOGLE_CLIENT_ID no está configurado en el servidor."
        )

    try:
        payload = google_id_token.verify_oauth2_token(
            id_token, _google_request, client_id.strip()
        )
    except (GoogleAuthError, ValueError, TypeError) as exc:
        raise InvalidGoogleTokenError(
            "El token de Google es inválido o expiró."
        ) from exc

    if payload.get("iss") not in GOOGLE_ISSUERS:
        raise InvalidGoogleTokenError("Emisor del token de Google inválido.")

    if payload.get("email_verified") is not True:
        raise InvalidGoogleTokenError(
            "La cuenta de Google no tiene el correo verificado."
        )

    email = payload.get("email")
    if not isinstance(email, str) or not email.strip():
        raise InvalidGoogleTokenError(
            "El token de Google no contiene un email válido."
        )

    email_normalizado = email.strip().lower()
    user = find_user_by_email(email_normalizado)
    if not user:
        raise UserNotFoundError(
            f"El usuario con email {email_normalizado} no existe."
        )

    if not user.activo:
        raise UserBlockedError(
            f"El usuario con email {email_normalizado} está bloqueado."
        )

    if user.rol.nombre == ROL_ADMINISTRADOR:
        raise AdminCannotUseApiError(
            "Los administradores deben acceder desde el panel de administración."
        )

    return user


def autenticar_admin(email: str, password: str) -> User:
    """
    Autentica a un usuario verificando su email y contraseña y que tenga rol administrador.
    Args:
        email (str): El email del usuario.
        password (str): La contraseña proporcionada por el usuario.
    Returns:
        User: La instancia del usuario si la autenticación es exitosa.
    Raises:
        UserNotFoundError: Si el email ingresado no se encuentra registrado en la base de datos.
        IncorrectPasswordError: Si la contraseña es incorrecta.
        UserIsNotAdminError: Si el usuario no posee rol administrador.
    """

    user = _autenticar(email, password)

    if user.rol.nombre != ROL_ADMINISTRADOR:
        raise UserIsNotAdminError(
            f"El usuario ingresado no posee rol administrador."
        )

    return user


def _check_password(password: str, hashed_password: str) -> bool:
    """Verifica si la contraseña proporcionada coincide con un hash."""

    return bcrypt.checkpw(
        password.encode("utf-8"), hashed_password.encode("utf-8")
    )


def hash_password(password: str) -> str:
    """Genera un hash seguro para la contraseña proporcionada."""

    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed_password.decode("utf-8")


# TOKEN JWT:

JWT_EXPIRATION_HOURS = 12


def generar_token_api(user: User, secret_key: str) -> str:
    """Genera un token JWT firmado con los datos del usuario y expiración.

    Args:
        user (User): Entidad del usuario autenticado.
        secret_key (str): Clave secreta del sistema para la firma criptográfica.

    Returns:
        str: Token JWT codificado en Base64.
    """
    ahora = datetime.now(timezone.utc)
    payload = {
        "jti": str(uuid.uuid4()),
        "sub": str(user.id),
        "email": user.email,
        "rol": user.rol.nombre,
        "iat": ahora,
        "exp": ahora + timedelta(hours=JWT_EXPIRATION_HOURS),
    }
    return jwt.encode(payload, secret_key, algorithm="HS256")


def verificar_token_api(token: str, secret_key: str) -> User | None:
    """Valida la firma y expiración del JWT.

    Args:
        token (str): Token Bearer proporcionado por el cliente.
        secret_key (str): Clave secreta con la que fue firmado el token.

    Returns:
        User | None: Entidad User si el token es válido y el usuario sigue activo;
        None si expiró, fue adulterado o el usuario está inactivo/eliminado.
    """
    try:
        payload = jwt.decode(
            token,
            secret_key,
            algorithms=["HS256"],
            options={"require": ["exp", "iat", "sub", "jti"]},
        )
        if not isinstance(payload["exp"], int) or isinstance(
            payload["exp"], bool
        ):
            return None
        # La expiración también debe ser representable para registrar el logout.
        datetime.fromtimestamp(payload["exp"], tz=timezone.utc)

        jti = payload.get("jti")
        if (
            not isinstance(jti, str)
            or len(jti) != 36
            or token_esta_revocado(jti)
        ):
            return None

        user_id = payload.get("sub")
        if (
            not isinstance(user_id, str)
            or not user_id.isascii()
            or not user_id.isdigit()
        ):
            return None
        user_id = int(user_id)
        if not 0 < user_id <= 2_147_483_647:
            return None
        user = find_user_by_id(user_id)
        if not user or not user.activo or user.fecha_eliminacion is not None:
            return None

        return user

    except (
        jwt.InvalidTokenError,
        ValueError,
        TypeError,
        OverflowError,
        OSError,
    ):
        return None


def revocar_token_api(token: str, secret_key: str) -> bool:
    """Persiste la revocación, válida también después de reiniciar el servidor."""
    try:
        # Se decodifica sin verificar expiración por si justo venció
        payload = jwt.decode(
            token,
            secret_key,
            algorithms=["HS256"],
            options={"verify_exp": False},
        )
        jti = payload.get("jti")
        if not isinstance(jti, str) or len(jti) != 36:
            return False
        expiracion = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
        if not token_esta_revocado(jti):
            db.session.add(TokenRevocado(jti=jti, expiracion=expiracion))
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                if not token_esta_revocado(jti):
                    raise
        return True
    except (
        jwt.InvalidTokenError,
        KeyError,
        ValueError,
        TypeError,
        OverflowError,
        OSError,
    ):
        return False


def serializar_usuario_api(usuario):
    """Expone la identidad vigente y el sector del Jefe, sin datos sensibles."""
    sector_id = (
        find_sector_id_by_user_id(usuario.id)
        if usuario.rol.nombre == ROL_JEFE_SERVICIO
        else None
    )
    sector = get_sector_by_id(sector_id) if sector_id is not None else None
    return {
        "id": usuario.id,
        "email": usuario.email,
        "nombre": usuario.nombre,
        "apellido": usuario.apellido,
        "rol": usuario.rol.nombre,
        "sector_id": sector.id if sector else None,
        "sector": (
            {"id": sector.id, "nombre": sector.nombre} if sector else None
        ),
    }
