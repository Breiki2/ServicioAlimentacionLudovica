import uuid

import bcrypt
from core.auth.exceptions import IncorrectPasswordError
from core.users.exceptions import AdminCannotUseApiError, UserBlockedError, UserNotFoundError, UserIsNotAdminError
from core.constants import ROL_ADMINISTRADOR
from core.models.user import User
from core.users.queries import find_user_by_email, find_user_by_id
from datetime import datetime, timezone, timedelta
import jwt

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
        UserBlockedError: Si las credenciales son válidas pero el usuario está bloqueado.
    """

    user = find_user_by_email(email.strip().lower())

    if not user:
        raise UserNotFoundError(f"El usuario con email {email} no existe.")

    if not _check_password(password, user.password_hash):
        raise IncorrectPasswordError(f"La contraseña es incorrecta.")

    if not user.activo:
        raise UserBlockedError(f"El usuario con email {email} está bloqueado.")

    return user

def autenticar_api(email: str, password: str) -> User:
    """Autentica a un usuario para la API operativa.
    Verifica credenciales y que el usuario tenga un rol operativo habilitado
    para la API (no permite administradores).
    Raises:
        AdminCannotUseApiError: Si el usuario tiene rol Administrador.
    """
    user = _autenticar(email, password)
    if user.rol.nombre == ROL_ADMINISTRADOR:
        raise AdminCannotUseApiError("Los administradores deben acceder desde el panel de administración.")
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
        UserBlockedError: Si las credenciales son válidas pero el usuario está bloqueado.
        UserIsNotAdminError: Si el usuario no posee rol administrador.
    """
    
    user = _autenticar(email, password)

    if user.rol.nombre != ROL_ADMINISTRADOR:
        raise UserIsNotAdminError(f"El usuario ingresado no posee rol administrador.")

    return user

def _check_password(password: str, hashed_password: str) -> bool:
    """Verifica si la contraseña proporcionada coincide con un hash."""

    return bcrypt.checkpw(password.encode("utf-8"), hashed_password.encode("utf-8"))

def hash_password(password: str) -> str:
    """Genera un hash seguro para la contraseña proporcionada."""

    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode("utf-8"), salt)
    return hashed_password.decode("utf-8")

# TOKEN JWT:

JWT_EXPIRATION_HOURS = 2
_TOKENS_REVOCADOS = set()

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
        payload = jwt.decode(token, secret_key, algorithms=["HS256"])

        jti = payload.get("jti")
        if jti and jti in _TOKENS_REVOCADOS:
            return None
        
        user_id = payload.get("sub")
        if not user_id:
            return None

        user = find_user_by_id(int(user_id))
        if not user or not user.activo or user.fecha_eliminacion is not None:
            return None

        return user

    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        return None

def revocar_token_api(token: str, secret_key: str) -> bool:
    """Extrae el jti del token y lo agrega a la lista de revocados."""
    try:
        # Se decodifica sin verificar expiración por si justo venció
        payload = jwt.decode(token, secret_key, algorithms=["HS256"], options={"verify_exp": False})
        jti = payload.get("jti")
        if jti:
            _TOKENS_REVOCADOS.add(jti)
            return True
        return False
    except jwt.InvalidTokenError:
        return False