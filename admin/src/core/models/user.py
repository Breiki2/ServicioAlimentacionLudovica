from core.database import BaseModel, TimestampMixin, SoftDeleteMixin
from sqlalchemy import Boolean, Index, String, text, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

class User(BaseModel, TimestampMixin, SoftDeleteMixin):

    __tablename__ = 'users'

    id: Mapped[int] = mapped_column(primary_key=True)
    dni: Mapped[int] = mapped_column(Integer, nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    nombre: Mapped[str] = mapped_column(String(50), nullable=False)
    apellido: Mapped[str] = mapped_column(String(50), nullable=False)

    rol_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    rol: Mapped["Rol"] = relationship()

    # exige unicidad para los registros que NO están borrados:
    __table_args__ = (
        Index(
            'uq_user_email_activo', 
            'email', 
            unique=True, 
            postgresql_where=text("fecha_eliminacion is NULL"),
            sqlite_where=text("fecha_eliminacion is NULL")
        ),
        Index(
            'uq_user_email_activo_sin_distinguir_mayusculas',
            text("lower(email)"),
            unique=True,
            postgresql_where=text("fecha_eliminacion is NULL"),
            sqlite_where=text("fecha_eliminacion is NULL")
        ),
        Index(
            'uq_user_dni_activo',
            'dni',
            unique=True,
            postgresql_where=text("fecha_eliminacion is NULL"),
            sqlite_where=text("fecha_eliminacion is NULL")
        ),
    )
