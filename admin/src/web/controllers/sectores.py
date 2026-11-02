"""Pantallas administrativas de sectores, con respuestas HTML."""

from flask import (
    Blueprint,
    abort,
    flash,
    redirect,
    render_template,
    request,
    url_for,
)

from core.sectores import queries, services
from core.sectores.validators import validar_filtros_listado
from web.decorators import admin_required

bp = Blueprint("sectores", __name__, url_prefix="/sectors")


def _form_data():
    """Extrae del request los campos del formulario de sector.

    Returns:
        dict: nombre, descripcion, activo y jefes (lista de ids como string).
    """
    return {
        "nombre": request.form.get("nombre", ""),
        "descripcion": request.form.get("descripcion", ""),
        "activo": request.form.get("activo", ""),
        "jefes": request.form.getlist("jefes"),
    }

def _get_sector_or_404(sector_id):
    """Obtiene el sector o corta la petición con 404 si no existe."""
    sector = queries.get_sector_by_id(sector_id)
    if sector is None:
        abort(404)
    return sector



def _render_form(form, errores, sector=None, status=200):
    """Renderiza el formulario de alta (sin `sector`) o de edición.

    Args:
        form (dict): Valores a mostrar en los campos.
        errores (dict): Mensajes de error por campo.
        sector (Sector | None): Sector en edición.
        status (int): Código HTTP de la respuesta.
    """
    jefes_disponibles = queries.listar_jefes_servicio() if sector else []
    return (
        render_template(
            "sectores/form.html",
            form=form,
            errores=errores,
            sector=sector,
            jefes_disponibles=jefes_disponibles,
        ),
        status,
    )


@bp.get("/new")
@admin_required
def new():
    """Muestra el formulario de alta de sector."""
    return _render_form({"activo": "activo"}, {})


@bp.post("/new")
@admin_required
def create():
    """Procesa el alta de un sector.

    Si los datos son válidos crea el sector y redirige con un mensaje de éxito;
    si no, vuelve a mostrar el formulario con los errores y lo ingresado.
    """
    form = _form_data()
    sector, errores = services.crear_sector(
        form["nombre"], form["descripcion"], form["activo"]
    )

    if errores:
        flash(
            "No se pudo crear el sector. Revisá los datos ingresados.", "error"
        )
        return _render_form(form, errores, status=400)

    flash(f'El sector "{sector.nombre}" se creó correctamente.', "success")
    return redirect(url_for(".new"))


@bp.get("/<int:sector_id>/edit")
@admin_required
def edit(sector_id):
    """Muestra el formulario de edición con los datos actuales del sector."""
    sector = _get_sector_or_404(sector_id)
    form = {
        "nombre": sector.nombre,
        "descripcion": sector.descripcion,
        "activo": "activo" if sector.activo else "inactivo",
        "jefes": [str(jefe.id) for jefe in sector.jefes],
    }
    return _render_form(form, {}, sector)


@bp.post("/<int:sector_id>/edit")
@admin_required
def update(sector_id):
    """Procesa la modificación de un sector.

    Si los datos son válidos guarda los cambios y redirige a la edición con un
    mensaje de éxito; si no, vuelve a mostrar el formulario con los errores.
    """
    sector = _get_sector_or_404(sector_id)
    form = _form_data()
    actualizado, errores = services.modificar_sector(
        sector,
        form["nombre"],
        form["descripcion"],
        form["activo"],
        form["jefes"],
    )

    if errores:
        flash(
            "No se pudo modificar el sector. Revisá los datos ingresados.",
            "error",
        )
        return _render_form(form, errores, sector, status=400)

    flash(
        f'El sector "{actualizado.nombre}" se modificó correctamente.',
        "success",
    )
    return redirect(url_for(".edit", sector_id=sector_id))


@bp.get("/<int:sector_id>/delete")
@admin_required
def confirm_delete(sector_id):
    """Muestra la confirmación para retirar un sector, indicando si se eliminará o desactivará."""
    sector = _get_sector_or_404(sector_id)
    accion, error = services.evaluar_retiro(sector)
    return render_template(
        "sectores/delete.html", sector=sector, accion=accion, error=error
    )


@bp.post("/<int:sector_id>/delete")
@admin_required
def delete(sector_id):
    """Elimina (baja lógica) o desactiva el sector según sus asociaciones.

    Si no se puede retirar, vuelve a mostrar la confirmación con el motivo.
    """
    sector = _get_sector_or_404(sector_id)
    nombre = sector.nombre
    accion, error = services.retirar_sector(sector)

    if error:
        return (
            render_template(
                "sectores/delete.html", sector=sector, accion=None, error=error
            ),
            409,
        )

    if accion == services.RETIRO_ELIMINAR:
        flash(f'El sector "{nombre}" se eliminó correctamente.', "success")
        return redirect(url_for("home"))

    flash(
        f'El sector "{nombre}" tiene información asociada: se desactivó y se conserva su historial.',
        "success",
    )
    return redirect(url_for(".edit", sector_id=sector_id))


@bp.get("/list")
@bp.get("")
@admin_required
def index():
    """Muestra el listado paginado de sectores con filtros combinables y orden.

    Los filtros llegan por query string (nombre, activo, jefe_id, orden, dir,
    page). Los valores inválidos se ignoran y se informan en el formulario.
    """
    filtros, errores = validar_filtros_listado(request.args)
    resultado = services.obtener_listado_sectores(filtros)

    form = {
        "nombre": filtros["nombre"],
        "activo": {True: "activo", False: "inactivo"}.get(
            filtros["activo"], ""
        ),
        "jefe_id": filtros["jefe_id"],
        "orden": filtros["orden"],
        "dir": filtros["direccion"],
    }
    return render_template(
        "sectores/index.html",
        form=form,
        errores=errores,
        jefes_disponibles=queries.listar_jefes_servicio(),
        **resultado,
    )
