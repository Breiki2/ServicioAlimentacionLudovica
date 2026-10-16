"""Controlador HTML para la administración de usuarios del sistema."""

from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for

from core.constants import ROL_ADMINISTRADOR, ROL_JEFE_SERVICIO
from core.users import queries, services
from web.decorators import admin_required

bp = Blueprint("users", __name__, url_prefix="/users")


def _form_data() -> dict:
    """Extrae del request los campos del formulario de usuario."""
    return {
        "dni": request.form.get("dni", "").strip(),
        "email": request.form.get("email", "").strip(),
        "nombre": request.form.get("nombre", "").strip(),
        "apellido": request.form.get("apellido", "").strip(),
        "rol": request.form.get("rol", "").strip(),
        "sector_id": request.form.get("sector_id", "").strip(),
        "password": request.form.get("password", ""),
        "confirm_password": request.form.get("confirm_password", ""),
        "activo": request.form.get("activo"),
    }


def _render_form(form: dict, errores: dict, usuario=None, status: int = 200):
    """Renderiza el formulario de alta (sin `usuario`) o de edición."""
    roles = queries.listar_roles()
    sectores = queries.listar_sectores_activos()
    return render_template(
        "users/form.html",
        form=form,
        errores=errores,
        usuario=usuario,
        roles=roles,
        sectores=sectores,
    ), status


@bp.get("")
@admin_required
def index():
    """Listado paginado de usuarios con filtros combinables y ordenamiento."""
    email = request.args.get("email", "").strip()
    nombre = request.args.get("nombre", "").strip()
    dni = request.args.get("dni", "").strip()
    activo_raw = request.args.get("activo", "").strip()

    activo = None
    if activo_raw in ("true", "1", "activo"):
        activo = True
    elif activo_raw in ("false", "0", "inactivo"):
        activo = False

    rol_id_raw = request.args.get("rol_id", "").strip()
    rol_id = int(rol_id_raw) if rol_id_raw.isdigit() else None

    sector_id_raw = request.args.get("sector_id", "").strip()
    sector_id = int(sector_id_raw) if sector_id_raw.isdigit() else None

    orden = request.args.get("orden", "fecha_creacion")
    if orden not in ("fecha_creacion", "apellido_nombre", "email"):
        orden = "fecha_creacion"

    direccion = request.args.get("dir", "asc").lower()
    if direccion not in ("asc", "desc"):
        direccion = "asc"

    page_raw = request.args.get("page", "1")
    try:
        pagina = max(1, int(page_raw))
    except (ValueError, TypeError):
        pagina = 1

    filtros = {
        "email": email or None,
        "nombre": nombre or None,
        "dni": dni or None,
        "activo": activo,
        "rol_id": rol_id,
        "sector_id": sector_id,
        "orden": orden,
        "direccion": direccion,
    }

    resultado = services.obtener_listado_usuarios(filtros, pagina=pagina)
    roles = queries.listar_roles()
    sectores = queries.listar_sectores_activos()

    form_filtros = {
        "email": email,
        "nombre": nombre,
        "dni": dni,
        "activo": activo_raw,
        "rol_id": rol_id or "",
        "sector_id": sector_id or "",
        "orden": orden,
        "dir": direccion,
    }

    return render_template(
        "users/index.html",
        usuarios=resultado["usuarios"],
        paginacion=resultado["paginacion"],
        form=form_filtros,
        roles=roles,
        sectores=sectores,
    )


@bp.get("/new")
@admin_required
def new():
    """Muestra el formulario para crear un nuevo usuario."""
    return _render_form({"activo": True}, {})


@bp.post("/new")
@admin_required
def create():
    """Procesa el alta de un nuevo usuario."""
    form = _form_data()
    usuario, errores = services.crear_usuario(form)
    if errores:
        flash("No se pudo crear el usuario. Revisa los datos ingresados.", "error")
        return _render_form(form, errores, status=400)

    flash(f"El usuario {usuario.email} fue creado exitosamente.", "success")
    return redirect(url_for("users.index"))


@bp.get("/<int:user_id>/edit")
@admin_required
def edit(user_id: int):
    """Muestra el formulario de edición de un usuario."""
    usuario = queries.find_user_by_id(user_id)
    if not usuario or usuario.fecha_eliminacion is not None:
        abort(404)

    sector_id = queries.find_sector_id_by_user_id(usuario.id)
    form = {
        "dni": usuario.dni,
        "email": usuario.email,
        "nombre": usuario.nombre,
        "apellido": usuario.apellido,
        "rol": usuario.rol.nombre,
        "sector_id": sector_id or "",
        "activo": usuario.activo,
    }
    return _render_form(form, {}, usuario=usuario)


@bp.post("/<int:user_id>/edit")
@admin_required
def update(user_id: int):
    """Procesa la modificación de los datos de un usuario."""
    usuario = queries.find_user_by_id(user_id)
    if not usuario or usuario.fecha_eliminacion is not None:
        abort(404)

    form = _form_data()
    # Si ingresó contraseña, validar confirmación
    if form.get("password") and form.get("password") != form.get("confirm_password"):
        errores = {"confirm_password": "Las contraseñas no coinciden."}
        flash("No se pudo modificar el usuario. Revisa los datos ingresados.", "error")
        return _render_form(form, errores, usuario=usuario, status=400)

    datos = dict(form)
    datos["activo"] = bool(form.get("activo"))

    usuario_actualizado, errores = services.modificar_user(user_id, datos)
    if errores:
        flash("No se pudo modificar el usuario. Revisa los datos ingresados.", "error")
        return _render_form(form, errores, usuario=usuario, status=400)

    flash(f"El usuario {usuario_actualizado.email} fue modificado exitosamente.", "success")
    return redirect(url_for("users.index"))


@bp.post("/<int:user_id>/toggle-block")
@admin_required
def toggle_block(user_id: int):
    """Bloquea o desbloquea un usuario."""
    usuario, errores = services.toggle_block_user(user_id)
    if errores:
        flash(errores.get("general", "No se pudo cambiar el estado del usuario."), "error")
    else:
        accion = "desbloqueado" if usuario.activo else "bloqueado"
        flash(f"El usuario {usuario.email} ha sido {accion} exitosamente.", "success")

    return redirect(request.referrer or url_for("users.index"))


@bp.post("/<int:user_id>/delete")
@admin_required
def delete(user_id: int):
    """Elimina lógicamente un usuario."""
    try:
        exito, mensaje = services.soft_delete_user(user_id)
        if exito:
            flash(mensaje, "success")
        else:
            flash("No se pudo eliminar el usuario.", "error")
    except ValueError as e:
        flash(str(e), "error")
    except Exception as e:
        current_app.logger.error("Error al eliminar usuario %s: %s", user_id, e, exc_info=True)
        flash("Error interno al intentar eliminar el usuario.", "error")

    return redirect(url_for("users.index"))

