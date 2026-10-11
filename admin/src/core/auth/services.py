import bcrypt
from core.auth.exceptions import IncorrectPasswordError
from core.users.exceptions import UserBlockedError, UserNotFoundError, UserIsNotAdminError
from core.constants import ROL_ADMINISTRADOR
from core.models.user import User
from core.users.queries import find_user_by_email, find_user_by_id
from datetime import datetime, timezone, timedelta
import jwt

def autenticar(email: str, password: str) -> User:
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
    
    user = autenticar(email, password)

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

def generar_token_api(user: User, secret_key: str) -> str:
    """Genera un token JWT firmado con los datos del usuario y expiración."""
    ahora = datetime.now(timezone.utc)
    payload = {
        "sub": user.id,
        "email": user.email,
        "rol": user.rol.nombre,
        "iat": ahora,
        "exp": ahora + timedelta(hours=JWT_EXPIRATION_HOURS),
    }
    return jwt.encode(payload, secret_key, algorithm="HS256")

def verificar_token_api(token: str, secret_key: str) -> User | None:
    """Valida la firma y expiración del JWT. 
    
    Devuelve la entidad User si es válido y está activo, o None si expiró o fue adulterado.
    """
    try:
        payload = jwt.decode(token, secret_key, algorithms=["HS256"])
        user_id = payload.get("sub")
        if not user_id:
            return None
        user = find_user_by_id(user_id)
        # Importante: verificar que el usuario exista, no esté eliminado y siga activo
        if not user or not user.activo or user.fecha_eliminacion is not None:
            return None
        return user
    except (jwt.ExpiredSignatureError, jwt.InvalidTokenError):
        # El token expiró o la firma es inválida
        return None