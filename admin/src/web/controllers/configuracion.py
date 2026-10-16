"""Controlador HTML para los parametros generales del sistema."""

from flask import Blueprint, flash, redirect, render_template, request, url_for

from core.configuracion import services
from web.decorators import admin_required

bp = Blueprint("configuracion", __name__, url_prefix="/settings")


def _form_data() -> dict:
    """Extrae del request los campos del formulario de configuracion."""
    return {
        "elementos_por_pagina": request.form.get("elementos_por_pagina", ""),
        "modo_mantenimiento": request.form.get("modo_mantenimiento"),
        "mensaje_mantenimiento": request.form.get("mensaje_mantenimiento", ""),
    }


def _configuracion_a_form(configuracion) -> dict:
    """Convierte la configuracion vigente a los valores del formulario."""
    return {
        "elementos_por_pagina": configuracion.elementos_por_pagina,
        "modo_mantenimiento": configuracion.modo_mantenimiento,
        "mensaje_mantenimiento": configuracion.mensaje_mantenimiento,
    }


def _render_form(form: dict, errores: dict, status: int = 200):
    """Renderiza la pantalla de parametros generales.

    Args:
        form (dict): Valores a mostrar en el formulario.
        errores (dict): Mensajes de error por campo.
        status (int): Codigo HTTP de la respuesta.
    """
    return render_template(
        "configuracion/form.html",
        form=form,
        errores=errores,
    ), status


@bp.get("")
@admin_required
def edit():
    """Muestra la configuracion general vigente."""
    configuracion = services.obtener_configuracion()
    return _render_form(_configuracion_a_form(configuracion), {})


@bp.post("")
@admin_required
def update():
    """Procesa la modificacion de los parametros generales."""
    form = _form_data()
    _, errores = services.actualizar_configuracion(
        form["elementos_por_pagina"],
        form["modo_mantenimiento"],
        form["mensaje_mantenimiento"],
    )

    if errores:
        flash(
            "No se pudo guardar la configuracion. Revisa los datos ingresados.",
            "error",
        )
        return _render_form(form, errores, status=400)

    flash("La configuracion general se actualizo correctamente.", "success")
    return redirect(url_for("configuracion.edit"))
