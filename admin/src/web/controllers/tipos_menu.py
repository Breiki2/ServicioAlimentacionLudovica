"""Pantallas administrativas para tipos de menú con respuestas HTML."""

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from core.tipos_menu import services
from core.tipos_menu.validators import validar_filtros_listado
from web.decorators import admin_required

bp = Blueprint("tipos_menu", __name__, url_prefix="/menu-types")


def _form_data():
    """Extrae del request los campos del formulario de tipo de menú.

    Returns:
        dict: nombre y estado ('activo' o 'inactivo').
    """
    return {
        "nombre": request.form.get("nombre", ""),
        "activo": request.form.get("activo", "activo"),
    }


def _get_tipo_menu_or_404(tipo_menu_id: int):
    """Obtiene el tipo de menú o devuelve 404 si no existe."""
    tipo_menu = services.obtener_tipo_menu(tipo_menu_id)
    if tipo_menu is None:
        abort(404)
    return tipo_menu


def _render_form(form, errores, tipo_menu=None, status=200):
    """Renderiza el formulario de alta (sin `tipo_menu`) o de edición."""
    return (
        render_template(
            "tipos_menu/form.html",
            form=form,
            errores=errores,
            tipo_menu=tipo_menu,
        ),
        status,
    )


@bp.get("/list")
@bp.get("")
@admin_required
def index():
    """Muestra el listado paginado de tipos de menú con filtros y orden."""
    filtros, errores = validar_filtros_listado(request.args)
    resultado = services.obtener_listado_tipos_menu(filtros)

    form = {
        "nombre": filtros["nombre"],
        "activo": {True: "activo", False: "inactivo"}.get(
            filtros["activo"], ""
        ),
        "orden": filtros["orden"],
        "dir": filtros["direccion"],
    }
    return render_template(
        "tipos_menu/index.html",
        form=form,
        errores=errores,
        **resultado,
    )


@bp.get("/new")
@admin_required
def new():
    """Muestra el formulario para crear un nuevo tipo de menú."""
    return _render_form({"activo": "activo"}, {})


@bp.post("/new")
@admin_required
def create():
    """Procesa el alta de un tipo de menú."""
    form = _form_data()
    tipo_menu, errores = services.crear_tipo_menu(
        form["nombre"], form["activo"]
    )

    if errores:
        flash(
            "No se pudo crear el tipo de menú. Revisá los datos ingresados.",
            "error",
        )
        return _render_form(form, errores, status=400)

    flash(
        f'El tipo de menú "{tipo_menu.nombre}" se creó correctamente.',
        "success",
    )
    return redirect(url_for(".index"))


@bp.get("/<int:tipo_menu_id>/edit")
@admin_required
def edit(tipo_menu_id: int):
    """Muestra el formulario de edición con los datos actuales."""
    tipo_menu = _get_tipo_menu_or_404(tipo_menu_id)
    form = {
        "nombre": tipo_menu.nombre,
        "activo": "activo" if tipo_menu.activo else "inactivo",
    }
    return _render_form(form, {}, tipo_menu)


@bp.post("/<int:tipo_menu_id>/edit")
@admin_required
def update(tipo_menu_id: int):
    """Procesa la modificación de un tipo de menú."""
    tipo_menu = _get_tipo_menu_or_404(tipo_menu_id)
    form = _form_data()
    actualizado, errores = services.modificar_tipo_menu(
        tipo_menu, form["nombre"], form["activo"]
    )

    if errores:
        flash(
            "No se pudo modificar el tipo de menú. Revisá los datos ingresados.",
            "error",
        )
        return _render_form(form, errores, tipo_menu, status=400)

    flash(
        f'El tipo de menú "{actualizado.nombre}" se modificó correctamente.',
        "success",
    )
    return redirect(url_for(".index"))


@bp.get("/<int:tipo_menu_id>/delete")
@admin_required
def confirm_delete(tipo_menu_id: int):
    """Muestra la pantalla de confirmación para retirar o eliminar un tipo de menú."""
    tipo_menu = _get_tipo_menu_or_404(tipo_menu_id)
    accion, error, detalles = services.evaluar_retiro(tipo_menu)
    return render_template(
        "tipos_menu/delete.html",
        tipo_menu=tipo_menu,
        accion=accion,
        error=error,
        detalles=detalles,
    )


@bp.post("/<int:tipo_menu_id>/delete")
@admin_required
def delete(tipo_menu_id: int):
    """Elimina físicamente o desactiva el tipo de menú según sus asociaciones."""
    tipo_menu = _get_tipo_menu_or_404(tipo_menu_id)
    nombre = tipo_menu.nombre
    accion, error = services.retirar_tipo_menu(tipo_menu)

    if error:
        return (
            render_template(
                "tipos_menu/delete.html",
                tipo_menu=tipo_menu,
                accion=None,
                error=error,
                detalles={},
            ),
            409,
        )

    if accion == services.RETIRO_ELIMINAR:
        flash(
            f'El tipo de menú "{nombre}" se eliminó correctamente.',
            "success",
        )
    else:
        flash(
            f'El tipo de menú "{nombre}" tiene información asociada: '
            "se desactivó y se conserva su historial.",
            "success",
        )

    return redirect(url_for(".index"))

