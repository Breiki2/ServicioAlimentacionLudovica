"""Servicios de consulta de catálogos sin dependencias HTTP."""

from core.catalogos import queries


def obtener_tipos_menu():
    """Devuelve el catálogo completo de menús sin datos internos."""
    return [
        {"id": tipo.id, "nombre": tipo.nombre}
        for tipo in queries.listar_tipos_menu()
    ]


def obtener_tipos_personal():
    """Devuelve el catálogo completo de tipos de personal."""
    return [
        {"id": tipo.id, "nombre": tipo.nombre}
        for tipo in queries.listar_tipos_personal()
    ]


def obtener_tipos_comida():
    """Devuelve el cat?logo completo de tipos de comida."""
    return [{"id": tipo.id, "nombre": tipo.nombre} for tipo in queries.listar_tipos_comida()]
