"""Vistas HTML para la administración de personal."""

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

from core.catalogos import queries as catalogos_queries
from core.personal import queries
from core.personal import services
from core.personal.services import ImportacionCsvError, importar_personal_csv
from core.personal.validators import validar_filtros_personal
from core.users.queries import listar_sectores_activos
from web.decorators import admin_required


bp = Blueprint("personal_admin", __name__, url_prefix="/staff")


@bp.get("")
@admin_required
def index():
    """Muestra el listado administrativo de personal."""
    args = request.args.copy()
    if "estado" not in args and "activo" not in args:
        args["estado"] = "todos"

    filtros, errores = validar_filtros_personal(args)
    pagina = filtros.pop("pagina")
    form = {
        "dni": args.get("dni", "").strip(),
        "nombre": args.get("nombre", "").strip(),
        "estado": args.get("estado", "todos").strip(),
        "tipo_personal_id": args.get("tipo_personal_id", ""),
        "sector_id": args.get("sector_id", ""),
        "orden": args.get("orden", "apellido_nombre"),
        "dir": args.get("dir", args.get("direccion", "asc")).lower(),
    }

    if errores:
        resultado = {
            "personnel": [],
            "paginacion": {"total": 0, "pagina": 1, "total_paginas": 1},
        }
        status = 400
    else:
        resultado = services.obtener_listado_personal(
            filtros, session["user"], pagina=pagina
        )
        status = 200

    return render_template(
        "personal/index.html",
        personal=resultado["personnel"],
        paginacion=resultado["paginacion"],
        form=form,
        errores=errores,
        tipos_personal=catalogos_queries.listar_tipos_personal(),
        sectores=listar_sectores_activos(),
    ), status


def _form_data():
    """Extrae los campos del formulario de personal."""
    return {
        "dni": request.form.get("dni", "").strip(),
        "nombre": request.form.get("nombre", "").strip(),
        "apellido": request.form.get("apellido", "").strip(),
        "estado": request.form.get("estado", "").strip(),
        "tipo_personal_id": request.form.get("tipo_personal_id", "").strip(),
        "tipo_menu_id": request.form.get("tipo_menu_id", "").strip(),
        "sector_id": request.form.get("sector_id", "").strip(),
    }


def _render_form(form, errores, personal=None, status=200):
    """Renderiza el formulario de alta o edición de personal."""
    return render_template(
        "personal/form.html",
        form=form,
        errores=errores,
        personal=personal,
        tipos_personal=catalogos_queries.listar_tipos_personal(),
        tipos_menu=catalogos_queries.listar_tipos_menu(),
        sectores=listar_sectores_activos(),
    ), status


@bp.get("/new")
@admin_required
def new():
    """Muestra el formulario para registrar personal."""
    return _render_form({"estado": "activo"}, {})


@bp.post("/new")
@admin_required
def create():
    """Registra una persona desde el formulario administrativo."""
    form = _form_data()
    personal, errores = services.crear_personal(**form)
    if errores:
        flash("No se pudo registrar la persona. Revisá los datos ingresados.", "error")
        return _render_form(form, errores, status=400)

    flash(f"La persona {personal.apellido}, {personal.nombre} fue registrada correctamente.", "success")
    return redirect(url_for("personal_admin.index"))


@bp.get("/<int:personal_id>/edit")
@admin_required
def edit(personal_id):
    """Muestra el formulario de edición de personal."""
    personal = queries.find_personal_by_id(personal_id)
    if not personal or personal.fecha_eliminacion is not None:
        abort(404)
    return _render_form(_personal_form(personal), {}, personal=personal)


@bp.post("/<int:personal_id>/edit")
@admin_required
def update(personal_id):
    """Actualiza una ficha de personal."""
    personal = queries.find_personal_by_id(personal_id)
    if not personal or personal.fecha_eliminacion is not None:
        abort(404)

    form = _form_data()
    actualizado, errores, status = services.modificar_personal(
        personal_id, form, session["user"]
    )
    if errores:
        flash("No se pudo modificar la persona. Revisá los datos ingresados.", "error")
        return _render_form(form, errores, personal=personal, status=status)

    flash(f"La persona {actualizado.apellido}, {actualizado.nombre} fue modificada correctamente.", "success")
    return redirect(url_for("personal_admin.index"))


@bp.post("/<int:personal_id>/delete")
@admin_required
def delete(personal_id):
    """Retira o desactiva una persona según su historial."""
    exito, mensaje, _status = services.soft_delete_personal(
        personal_id, session["user"]
    )
    flash(mensaje, "success" if exito else "error")
    return redirect(url_for("personal_admin.index"))


@bp.get("/import")
@admin_required
def import_page():
    """Muestra el formulario de importación CSV."""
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


def _personal_form(personal):
    """Convierte una ficha persistida al formato esperado por el formulario."""
    return {
        "dni": personal.dni,
        "nombre": personal.nombre,
        "apellido": personal.apellido,
        "estado": "activo" if personal.estado else "inactivo",
        "tipo_personal_id": personal.tipo_personal_id,
        "tipo_menu_id": personal.tipo_menu_id,
        "sector_id": personal.sector_id or "",
    }
