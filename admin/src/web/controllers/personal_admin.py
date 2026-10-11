"""Vistas HTML para la administración de personal."""

from flask import Blueprint, render_template, request

from core.personal.services import ImportacionCsvError, importar_personal_csv
from web.decorators import admin_required


bp = Blueprint("personal_admin", __name__, url_prefix="/staff")


@bp.get("")
@admin_required
def index():
    """Muestra la pantalla de importación masiva de personal."""
    return render_template("personal/import.html")


@bp.post("/import")
@admin_required
def import_file():
    """Procesa el CSV cargado y muestra el informe de resultados."""
    archivo = request.files.get("archivo")
    if archivo is None or not archivo.filename:
        return render_template(
            "personal/import.html",
            error="Seleccioná un archivo CSV.",
        ), 400

    try:
        informe = importar_personal_csv(archivo.stream)
    except ImportacionCsvError as error:
        return render_template(
            "personal/import.html",
            error=str(error),
        ), 400

    return render_template("personal/import.html", informe=informe)
