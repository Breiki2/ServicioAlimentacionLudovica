"""Tabla de asociación entre Jefes de Servicio y sectores."""

from core.database import BaseModel
from sqlalchemy import Column, ForeignKey, Table

# Asociación Jefe de Servicio ↔ sector (jefe_sector del modelo físico).
# La PK en usuario_id garantiza en la BD que un jefe pertenezca a un único sector;
# un sector puede tener varios jefes.
jefes_sector = Table(
    "jefes_sector",
    BaseModel.metadata,
    Column("usuario_id", ForeignKey("users.id"), primary_key=True),
    Column("sector_id", ForeignKey("sectores.id"), nullable=False),
)
