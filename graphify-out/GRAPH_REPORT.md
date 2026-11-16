# Graph Report - code  (2026-11-16)

## Corpus Check
- 263 files · ~113,986 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 10, .css 2, .example 1)

## Summary
- 2464 nodes · 4890 edges · 145 communities (110 shown, 35 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 234 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `49df75b9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- database.py
- authorizations.py
- catalogos/services.py
- test_autorizaciones_detalle_api.py
- test_personal_baja.py
- test_resident_lunches_api.py
- auth/services.py
- modificar_cupo
- evaluar_retiro
- test_cupos_api.py
- roles_required
- test_seed_sql_pgadmin.py
- calendar/index.ts
- personal_admin.py
- test_users_controller.py
- Calendar.vue
- tipos_menu.py
- error.py
- TotalesPeriodo.vue
- test_sectores_jefes_web.py
- create_app
- test_sectores_jefes.py
- calendar/index.ts
- rechazar_pedido
- token_revocado.py
- test_mantenimiento.py
- **Ampliaciones de la API**
- CuposView.vue
- ref_vueuse_core
- modificar_sector
- find_user_by_id
- users/services.py
- _get
- parametrize
- ref_vueuse_core
- modificar_pedido
- Componentes
- admin_required
- Template Jinja: templates/layout.html
- test_api_seguridad.py
- obtener_configuracion
- resumenes/services.py
- ref_lucide_vue
- asegurarVentana
- ref_vue
- cupos/validators.py
- db
- personal/services.py
- _error_conexion_bd
- components.json
- ResidentesView.vue
- DetalleAutorizacionView.vue
- validar_tipo_menu
- MantenimientoView.vue
- **Etapa 2**
- main.ts
- auth.ts
- roles_required
- _rutas_api
- tipos_menu/validators.py
- controllers/auth.py
- entregas.py
- layout.js
- configuracion/services.py
- evaluar_retiro
- test_seed_sql_pgadmin.py
- AppLayout.vue
- Personal
- PedidosView.vue
- entregas/services.py
- test_tipos_comida_api.py
- validar_generacion
- Estado del portal (Etapa 2) — 10/11/2026
- **Módulo de Entrega de pedidos**
- test_configuracion_api.py
- test_configuracion_controller.py
- portal
- tsconfig.app.json
- autorizacionService.ts
- AutorizacionView.vue
- **Requisitos técnicos y pautas de trabajo**
- _obtener_comidas_y_cupos
- **Módulo de Carga de Pedidos**
- Autorización de pedidos (Ampliaciones de la API, Etapa 2)
- **Módulo de Autorización**
- **Reportes y Estadísticas**
- pedidos/validators.py
- get_jefes_en_otro_sector
- auth/exceptions.py
- **Login y manejo de sesión**
- test_paginacion_configurada_se_aplica_a_consultas_api
- generar_token_api
- crear_pedido
- MantenimientoView.vue
- tsconfig.json
- **Arquitectura de la aplicación frontend**
- **Layout y navegación**
- autorizar_pedido
- AlertDialogContent.vue
- api-resident-lunches.md
- Textarea.vue
- validar_credenciales
- AGENTS.md: Reglas del Proyecto Ludovica y Rúbrica CRI-01..39
- get_sector_by_id
- users/services.py
- _rechazar
- button/index.ts
- Diagrama/Recurso: favicon.webp
- Diagrama/Recurso: hospital 2.jpg
- Diagrama/Recurso: hospital 3.jpg
- Diagrama/Recurso: hospital_fondo.jpg
- Diagrama/Recurso: hospital.jpg
- CLAUDE.md: Reglas de Trabajo y Entorno de Pruebas
- web
- Root README: Sistema de Gestión Hospital Sor María Ludovica
- env.d.ts
- test_tipos_comida_api.py
- AlertDialog.vue
- CalendarHeadCell.vue
- Fechas con pedidos para autorización
- client
- CalendarHeading.vue
- **Pedidos de comidas**
- ListadoAutorizaciones.vue
- api-exportaciones-autorizacion.md
- web/__init__.py
- test_seed_respeta_sector_previo_del_jefe_y_email_sin_mayusculas
- http.ts
- test_alimentacion_crea_residente_y_comedor_no_modifica
- **Pedidos de comidas**
- resumenes/services.py
- users/validators.py
- test_crear_y_modificar_tipo_menu
- pedidos/queries.py

## God Nodes (most connected - your core abstractions)
1. `roles_required()` - 52 edges
2. `BaseModel` - 45 edges
3. `admin_required()` - 42 edges
4. `Sector` - 41 edges
5. `TipoMenu` - 40 edges
6. `User` - 37 edges
7. `Personal` - 34 edges
8. `Pedido` - 28 edges
9. `Solicitud` - 28 edges
10. `crear_pedido()` - 26 edges

## Surprising Connections (you probably didn't know these)
- `headers()` --calls--> `generar_token_api()`  [INFERRED]
  admin/tests/conftest.py → admin/src/core/auth/services.py
- `_autenticar()` --uses--> `User`  [INFERRED]
  admin/src/core/auth/services.py → admin/src/core/models/user.py
- `autenticar_api()` --uses--> `User`  [INFERRED]
  admin/src/core/auth/services.py → admin/src/core/models/user.py
- `autenticar_admin()` --uses--> `User`  [INFERRED]
  admin/src/core/auth/services.py → admin/src/core/models/user.py
- `password_hash_api()` --calls--> `hash_password()`  [INFERRED]
  admin/tests/conftest.py → admin/src/core/auth/services.py

## Import Cycles
- 2-file cycle: `portal/src/components/ui/calendar/Calendar.vue -> portal/src/components/ui/calendar/index.ts -> portal/src/components/ui/calendar/Calendar.vue`
- 2-file cycle: `portal/src/components/ui/button/Button.vue -> portal/src/components/ui/button/index.ts -> portal/src/components/ui/button/Button.vue`

## Hyperedges (group relationships)
- **Interfaz Privada de Administración en Flask/Jinja** — admin_src_web_templates_layout_layout, admin_src_web_templates_users_index_index, admin_src_web_templates_sectores_index_index, admin_src_web_templates_personal_index_index [INFERRED 0.85]

## Communities (145 total, 35 thin omitted)

### Community 0 - "database.py"
Cohesion: 0.06
Nodes (14): BaseModel, CreationTimestampMixin, SoftDeleteMixin, TimestampMixin, Configuracion, Operacion, Permiso, ProgramacionPedido (+6 more)

### Community 1 - "authorizations.py"
Cohesion: 0.12
Nodes (8): obtener_detalle_pedido_autorizacion(), validar_filtros_fechas_autorizacion(), validar_filtros_listado_autorizacion(), get_authorization_detail(), list_authorization_dates(), list_authorizations(), reject_request(), update_authorization()

### Community 2 - "catalogos/services.py"
Cohesion: 0.12
Nodes (7): listar_tipos_menu(), obtener_tipos_comida(), obtener_tipos_menu(), obtener_tipos_personal(), meal_types(), menu_types(), personnel_types()

### Community 3 - "test_autorizaciones_detalle_api.py"
Cohesion: 0.08
Nodes (27): _autorizar(), _autorizar_api(), crear_pedido(), _cuerpo(), _detalle(), _entregar(), _rechazar_api(), test_autoriza_por_persona_y_comida_conservando_el_pedido() (+19 more)

### Community 4 - "test_personal_baja.py"
Cohesion: 0.13
Nodes (9): _cliente_autenticado(), test_baja_con_historial_desactiva_sin_ocultar(), test_baja_sin_historial_es_logica(), test_baja_sin_sesion_responde_401_antes_de_buscar(), test_comedor_no_puede_dar_de_baja(), test_error_de_integridad_revierte_la_baja(), test_jefe_no_puede_retirar_personal_ajeno_ni_residentes(), test_jefe_sin_sector_no_puede_dar_de_baja() (+1 more)

### Community 5 - "test_resident_lunches_api.py"
Cohesion: 0.10
Nodes (13): obtener_tipo_menu(), retirar_tipo_menu(), confirm_delete(), create(), delete(), edit(), _form_data(), _get_tipo_menu_or_404() (+5 more)

### Community 6 - "auth/services.py"
Cohesion: 0.12
Nodes (12): IncorrectPasswordError, _autenticar(), autenticar_admin(), autenticar_api(), _check_password(), AdminCannotUseApiError, UserBlockedError, UserError (+4 more)

### Community 7 - "modificar_cupo"
Cohesion: 0.10
Nodes (10): max_cantidad_autorizada_o_entregada(), obtener_cupo(), obtener_cupo_por_id(), obtener_sector(), obtener_sector_activo_de_jefe(), obtener_tipo_comida(), crear_cupo(), modificar_cupo() (+2 more)

### Community 8 - "evaluar_retiro"
Cohesion: 0.08
Nodes (18): props, emits, forwarded, props, delegatedProps, emits, forwarded, props (+10 more)

### Community 9 - "test_cupos_api.py"
Cohesion: 0.07
Nodes (18): _crear_cupo(), datos_cupo(), test_alimentacion_crea_cupo(), test_alimentacion_modifica_cupo(), test_alimentacion_y_comedor_obtienen_detalle(), test_cupo_inexistente_responde_404(), test_datos_invalidos_responden_400(), test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno() (+10 more)

### Community 10 - "roles_required"
Cohesion: 0.08
Nodes (8): serializar_usuario_api(), validar_filtros_personal(), validar_id_recurso(), index_personal(), show_personal(), soft_delete_personal_route(), update_personal_route(), personnel()

### Community 11 - "test_seed_sql_pgadmin.py"
Cohesion: 0.12
Nodes (8): _normalizar_hora(), _normalizar_modo_mantenimiento(), validar_configuracion(), test_actualizar_configuracion_crea_fila_unica(), test_obtener_configuracion_no_crea_fila_si_falta(), test_validar_configuracion_acepta_paginacion_en_rango(), test_validar_configuracion_rechaza_paginacion_fuera_de_rango(), test_validar_configuracion_requiere_mensaje_si_mantenimiento_activo()

### Community 12 - "calendar/index.ts"
Cohesion: 0.10
Nodes (14): delegatedProps, forwardedProps, props, delegatedProps, forwardedProps, props, props, props (+6 more)

### Community 13 - "personal_admin.py"
Cohesion: 0.21
Nodes (5): app(), bearer_headers(), headers(), password_hash_api(), usuarios_api()

### Community 14 - "test_users_controller.py"
Cohesion: 0.08
Nodes (16): _login_admin(), _login_jefe(), test_users_create_exitoso(), test_users_create_jefe_servicio_con_sector(), test_users_create_validaciones(), test_users_delete_administrador_rechazado(), test_users_edit_y_update(), test_users_index_filtros_y_orden() (+8 more)

### Community 15 - "Calendar.vue"
Cohesion: 0.08
Nodes (10): [DefineMonthTemplate, ReuseMonthTemplate], [DefineYearTemplate, ReuseYearTemplate], delegatedProps, emits, formatter, forwarded, placeholder, props (+2 more)

### Community 16 - "tipos_menu.py"
Cohesion: 0.22
Nodes (10): auth, router, login(), logout(), obtenerUsuarioActual(), RespuestaLogin, Usuario, guardarToken() (+2 more)

### Community 17 - "error.py"
Cohesion: 0.13
Nodes (12): bad_request(), _build_response(), conflict(), forbidden(), http_exception(), HTTPError, internal_server_error(), method_not_allowed() (+4 more)

### Community 18 - "TotalesPeriodo.vue"
Cohesion: 0.14
Nodes (13): tituloPeriodo, Agrupamiento, AGRUPAMIENTOS, cargando, cargar(), error, Grupo, grupos (+5 more)

### Community 19 - "test_sectores_jefes_web.py"
Cohesion: 0.07
Nodes (23): get_configuracion(), _guardar(), _sesion(), test_administrador_guarda_el_mensaje(), test_el_mensaje_guardado_se_muestra_en_el_formulario(), test_el_mensaje_se_guarda_sin_espacios_en_los_extremos(), test_formulario_valida_en_cliente_el_mensaje_obligatorio(), test_modificar_un_mensaje_existente() (+15 more)

### Community 20 - "create_app"
Cohesion: 0.17
Nodes (5): ensure_created(), init_app(), register_blueprints(), create_app(), test_produccion_requiere_secreto_de_entorno()

### Community 21 - "test_sectores_jefes.py"
Cohesion: 0.07
Nodes (20): _entero_positivo(), validar_filtros_listado(), _crear_jefe(), test_alta_sector_informa_error_en_activo(), test_filtro_activo_distingue_sectores(), test_sector_con_jefe_activo_no_se_desactiva_ni_retira(), test_sector_con_jefe_inactivo_se_desactiva_conservando_asociacion(), test_seed_funciona_con_sector_activo() (+12 more)

### Community 23 - "rechazar_pedido"
Cohesion: 0.07
Nodes (25): _condiciones_pedidos_autorizacion(), contar_pedidos_por_fecha_y_estado(), listar_fechas_con_pedidos(), listar_pedidos_para_autorizacion(), listar_solicitudes_activas(), obtener_datos_generales_pedido(), obtener_detalle_para_autorizacion(), obtener_estado_por_nombre() (+17 more)

### Community 24 - "token_revocado.py"
Cohesion: 0.18
Nodes (5): token_esta_revocado(), revocar_token_api(), verificar_token_api(), TokenRevocado, test_logout_revoca_token_en_base()

### Community 25 - "test_mantenimiento.py"
Cohesion: 0.10
Nodes (13): _activar(), client(), _guardar_desde_settings(), _sesion(), test_activar_bloquea_la_api_con_el_mensaje(), test_activar_sin_mensaje_muestra_error_y_no_bloquea(), test_desactivar_restablece_el_funcionamiento(), test_el_administrador_sigue_operando_en_mantenimiento() (+5 more)

### Community 26 - "**Ampliaciones de la API**"
Cohesion: 0.13
Nodes (15): **Ampliaciones de la API**, **Autenticación**, **Cupos por sector**, **Entregas**, **Exportaciones**, `GET /api/authorized-meals y GET /api/summaries/* — exportación a CSV.`, `GET /api/configuration — consultar parámetros generales necesarios para las interfaces.`, `GET /api/personnel, GET /api/personnel/{person_id} y GET /api/sectors/{sector_id}/personnel — sector actual en lugar de asignación vigente.` (+7 more)

### Community 27 - "CuposView.vue"
Cohesion: 0.05
Nodes (34): crearCupo(), listarCupos(), modificarCupo(), validarCupo(), cantidad, cantidadEditada, cargando, cargarCupos() (+26 more)

### Community 28 - "ref_vueuse_core"
Cohesion: 0.14
Nodes (9): delegatedProps, props, delegatedProps, props, delegatedProps, props, delegatedProps, forwardedProps (+1 more)

### Community 29 - "modificar_sector"
Cohesion: 0.18
Nodes (6): get_sector_by_nombre(), crear_sector(), _hay_jefes_nuevos(), modificar_sector(), validar_ids_jefes(), validar_sector()

### Community 30 - "find_user_by_id"
Cohesion: 0.21
Nodes (5): find_user_by_id(), listar_usuarios(), obtener_listado_usuarios(), soft_delete_user(), toggle_block_user()

### Community 31 - "users/services.py"
Cohesion: 0.20
Nodes (6): delegatedProps, emit, modelValue, props, props, props

### Community 32 - "_get"
Cohesion: 0.09
Nodes (14): _get(), _ids_listados(), _rango(), test_calendario_respeta_condicion_y_menu(), test_condicion_invalida_responde_400(), test_fechas_cuenta_pedidos_por_estado(), test_fechas_rechaza_filtros_invalidos(), test_fechas_respeta_rango_sector_y_estado() (+6 more)

### Community 33 - "parametrize"
Cohesion: 0.13
Nodes (7): test_cabecera_invalida_responde_401(), test_claims_invalidos_no_producen_500(), test_id_fuera_de_rango_no_llega_a_base(), test_login_operativo_permite_usar_token_sin_cookie(), test_login_rechaza_cuerpos_invalidos_sin_excepciones(), test_personal_rechaza_filtros_invalidos(), test_token_no_habilita_usuario_retirado()

### Community 34 - "ref_vueuse_core"
Cohesion: 0.17
Nodes (10): auth, email, errores, ingresando, mensajeError, mostrarPassword, password, ROLES (+2 more)

### Community 35 - "modificar_pedido"
Cohesion: 0.21
Nodes (8): obtener_pedido_por_id(), obtener_solicitudes_por_pedido(), pedido_tiene_historial(), delete_pedido(), modificar_pedido(), _obtener_sector(), _personas_por_comida(), _reemplazar_solicitudes()

### Community 36 - "Componentes"
Cohesion: 0.05
Nodes (37): Botón fantasma (contorno sobre oscuro), Botón principal relleno (Menta), Botón principal sobre fondo claro (Verde Ludovica), Cifra destacada (resumen), Componentes, Continuidad con la administración, Contrastes verificados (WCAG 2.1), Elevación (+29 more)

### Community 37 - "admin_required"
Cohesion: 0.11
Nodes (15): evaluar_retiro(), retirar_sector(), confirm_delete(), create(), delete(), edit(), _form_data(), _get_sector_or_404() (+7 more)

### Community 38 - "Template Jinja: templates/layout.html"
Cohesion: 0.15
Nodes (6): _configuracion_a_form(), edit(), _form_data(), _render_form(), update(), Template Jinja: configuracion/form.html

### Community 39 - "test_api_seguridad.py"
Cohesion: 0.06
Nodes (15): test_admin_solo_inicia_sesion_por_html(), test_alimentacion_crea_residente_y_comedor_no_modifica(), test_api_sectores_es_json_y_conserva_inactivos(), test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt(), test_catalogos_devuelven_datos_completos(), test_error_http_no_previsto_tambien_es_json(), test_jefe_crea_en_su_sector_y_no_crea_residentes(), test_jefe_no_modifica_ajenos_residentes_ni_traslada() (+7 more)

### Community 40 - "obtener_configuracion"
Cohesion: 0.18
Nodes (5): _configuracion_por_defecto(), obtener_configuracion(), serializar_configuracion(), _validar_fechas_disponibles(), show()

### Community 41 - "resumenes/services.py"
Cohesion: 0.40
Nodes (3): emits, modelValue, props

### Community 42 - "ref_lucide_vue"
Cohesion: 0.11
Nodes (13): delegatedProps, emits, forwarded, props, delegatedProps, forwardedProps, props, delegatedProps (+5 more)

### Community 43 - "asegurarVentana"
Cohesion: 0.20
Nodes (11): aplicarFiltros(), asegurarVentana(), cambiarVista(), cargarFechas(), cargarPedidos(), elegirDia(), irA(), limpiarFiltros() (+3 more)

### Community 44 - "ref_vue"
Cohesion: 0.12
Nodes (13): props, props, props, props, props, props, props, delegatedProps (+5 more)

### Community 45 - "cupos/validators.py"
Cohesion: 0.24
Nodes (4): _filtro_id(), _id_valido(), validar_cupo(), validar_filtros_api()

### Community 46 - "db"
Cohesion: 0.15
Nodes (12): environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+4 more)

### Community 47 - "personal/services.py"
Cohesion: 0.06
Nodes (18): Sector, TipoPersonal, listar_personal(), _catalogos_para_importacion(), _normalizar_nombre_csv(), obtener_listado_personal(), obtener_personal_sector(), obtener_personal_visible() (+10 more)

### Community 48 - "_error_conexion_bd"
Cohesion: 0.25
Nodes (4): reset_db(), reset_db(), seed_db(), _error_conexion_bd()

### Community 49 - "components.json"
Cohesion: 0.10
Nodes (20): aliases, components, composables, lib, ui, utils, font, iconLibrary (+12 more)

### Community 50 - "ResidentesView.vue"
Cohesion: 0.09
Nodes (23): generarAlmuerzosResidentes(), listarPersonal(), listarTiposPersonal(), validarPeriodo(), cargando, cargarResidentes(), confirmar(), desde (+15 more)

### Community 51 - "DetalleAutorizacionView.vue"
Cohesion: 0.05
Nodes (38): autorizarPedido(), obtenerPedido(), rechazarPedido(), alternarGrupo(), cancelarCorreccion(), Cantidad, cargando, cargar() (+30 more)

### Community 52 - "validar_tipo_menu"
Cohesion: 0.12
Nodes (8): crear_tipo_menu(), modificar_tipo_menu(), validar_tipo_menu(), test_validar_tipo_menu_datos_validos(), test_validar_tipo_menu_estado_invalido(), test_validar_tipo_menu_inactivo(), test_validar_tipo_menu_nombre_demasiado_largo(), test_validar_tipo_menu_nombre_vacio()

### Community 53 - "MantenimientoView.vue"
Cohesion: 0.29
Nodes (6): Configuracion, obtenerConfiguracion(), useConfigStore, config, route, router

### Community 54 - "**Etapa 2**"
Cohesion: 0.20
Nodes (10): **Descripción**, **Descripción**, **Diseño responsive y accesibilidad**, **Etapa 2**, **Manejo de errores y validaciones**, **Modo mantenimiento y configuración**, **Notas**, **Requerimientos funcionales** (+2 more)

### Community 55 - "main.ts"
Cohesion: 0.12
Nodes (14): ETIQUETAS, store, tema, app, auth, config, mensajes, alternar() (+6 more)

### Community 56 - "auth.ts"
Cohesion: 0.07
Nodes (17): agrupar_totales(), _celda(), generar_csv(), obtener_totales(), validar_filtros_exportacion(), consultar_comidas_autorizadas(), listar_comidas_autorizadas(), obtener_comidas_autorizadas_persona() (+9 more)

### Community 57 - "roles_required"
Cohesion: 0.06
Nodes (14): validar_filtros_api(), logout(), me(), index(), show_cupo(), update_quota(), roles_required(), create_pedido() (+6 more)

### Community 58 - "_rutas_api"
Cohesion: 0.25
Nodes (4): _rutas_api(), test_api_siempre_responde_json_y_no_expone_formularios(), test_cookie_administrativa_no_autentica_la_api(), test_toda_la_api_exige_bearer_antes_de_procesar_datos()

### Community 59 - "tipos_menu/validators.py"
Cohesion: 0.25
Nodes (3): _entero_positivo(), validar_filtros_listado(), test_validar_filtros_listado()

### Community 60 - "controllers/auth.py"
Cohesion: 0.12
Nodes (12): login(), logout(), me(), Template Jinja: auth/login.html, Template Jinja: auth/me.html, Template Jinja: templates/error.html, Template Jinja: templates/home.html, Template Jinja: templates/layout.html (+4 more)

### Community 61 - "entregas.py"
Cohesion: 0.11
Nodes (12): listar_entregas(), obtener_detalle_entrega(), obtener_resumen_entregas(), validar_filtros_entregas(), create_entrega(), get_entrega(), get_resumen_entregas(), list_entregas() (+4 more)

### Community 62 - "layout.js"
Cohesion: 0.31
Nodes (4): guardarPreferencia(), isSidebarHidden(), setSidebarHidden(), syncDesktopToggle()

### Community 63 - "configuracion/services.py"
Cohesion: 0.12
Nodes (7): obtener_elementos_por_pagina(), listar_cupos(), obtener_listado_cupos(), serializar_cupo(), obtener_listado_sectores(), serializar_sector(), obtener_listado_tipos_menu()

### Community 64 - "evaluar_retiro"
Cohesion: 0.07
Nodes (18): TipoMenu, get_tipo_menu_by_id(), contar_personal_asociado(), contar_solicitudes_asociadas(), get_tipo_menu_by_id(), get_tipo_menu_by_nombre(), listar_tipos_menu(), tiene_asociaciones() (+10 more)

### Community 65 - "test_seed_sql_pgadmin.py"
Cohesion: 0.26
Nodes (13): anterior, rango, siguiente, aFecha(), aIso(), diasDelCalendario(), lunesDe(), periodoVecino() (+5 more)

### Community 66 - "AppLayout.vue"
Cohesion: 0.16
Nodes (12): Rol, ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION, ROLES_OPERATIVOS, RUTA_INICIAL, auth, OPCIONES (+4 more)

### Community 67 - "Personal"
Cohesion: 0.05
Nodes (26): bloquear_solicitudes_autorizadas(), _condiciones_comidas_autorizadas(), consultar_resumen_entregas(), listar_entregas(), obtener_entrega(), _agrupar_personas(), _datos_persona(), registrar_entrega() (+18 more)

### Community 68 - "PedidosView.vue"
Cohesion: 0.05
Nodes (44): buscarPersonal(), crearPersonal(), eliminarPersonal(), listarTiposMenu(), listarTiposPersonal(), modificarPersonal(), Parametros, abrirAlta() (+36 more)

### Community 69 - "entregas/services.py"
Cohesion: 0.12
Nodes (10): _validar_fecha(), validar_filtros_autorizacion(), _validar_id(), validar_fecha_comidas_persona(), validar_filtros_comidas_autorizadas(), _es_id(), validar_entrega(), validar_filtros_resumen_entregas() (+2 more)

### Community 71 - "validar_generacion"
Cohesion: 0.25
Nodes (3): validar_generacion(), test_rango_y_exclusiones_validos(), test_rechaza_entradas_invalidas()

### Community 72 - "Estado del portal (Etapa 2) — 10/11/2026"
Cohesion: 0.15
Nodes (12): Conectados (se llaman hoy desde la app), Definidos en servicios, todavía sin uso desde ninguna vista, Diseño, Endpoints de la API, Estado del portal (Etapa 2) — 10/11/2026, Estructura del proyecto, Implementado y funcionando, Maqueta o placeholder (+4 more)

### Community 73 - "**Módulo de Entrega de pedidos**"
Cohesion: 0.29
Nodes (7): **Descripción**, **Endpoints sugeridos**, **Modo kiosco**, **Módulo de Entrega de pedidos**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 76 - "portal"
Cohesion: 0.22
Nodes (8): Compile and Hot-Reload for Development, Customize configuration, portal, Project Setup, Recommended Browser Setup, Recommended IDE Setup, Type-Check, Compile and Minify for Production, Type Support for `.vue` Imports in TS

### Community 77 - "tsconfig.app.json"
Cohesion: 0.22
Nodes (8): compilerOptions, noUncheckedIndexedAccess, paths, tsBuildInfoFile, exclude, extends, include, @vue/tsconfig/tsconfig.dom.json

### Community 78 - "autorizacionService.ts"
Cohesion: 0.11
Nodes (12): listar_roles(), create(), delete(), edit(), _form_data(), index(), new(), _render_form() (+4 more)

### Community 79 - "AutorizacionView.vue"
Cohesion: 0.08
Nodes (26): cargarCatalogos(), exportarAutorizaciones(), listarSectores(), listarTiposComida(), listarTiposMenu(), listarTodosLosSectores(), Parametros, cargando (+18 more)

### Community 80 - "**Requisitos técnicos y pautas de trabajo**"
Cohesion: 0.33
Nodes (5): 1 Requisitos técnicos, 2 Pautas de trabajo y entrega, 3 Información del servidor, Aclaraciones del 2/11, **Requisitos técnicos y pautas de trabajo**

### Community 81 - "_obtener_comidas_y_cupos"
Cohesion: 0.40
Nodes (3): bloquear_cupos(), obtener_comidas_por_nombre(), _obtener_comidas_y_cupos()

### Community 82 - "**Módulo de Carga de Pedidos**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Módulo de Carga de Pedidos**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 83 - "Autorización de pedidos (Ampliaciones de la API, Etapa 2)"
Cohesion: 0.33
Nodes (5): Autorización de pedidos (Ampliaciones de la API, Etapa 2), Concurrencia entre corrección y entrega, `GET /api/authorizations/{request_id}` — detalle para autorizar, `POST /api/authorizations/{request_id}/reject` — rechazo con motivo, `PUT /api/authorizations/{request_id}` — autorización nominada y corrección

### Community 84 - "**Módulo de Autorización**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Módulo de Autorización**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 85 - "**Reportes y Estadísticas**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Notas**, **Permisos**, **Reportes y Estadísticas**, **Requerimientos funcionales**

### Community 86 - "pedidos/validators.py"
Cohesion: 0.17
Nodes (7): _validar_comidas(), validar_datos_pedido(), _validar_excluidos(), _validar_fecha_iso(), _validar_id_persona(), _validar_personas(), validar_reemplazo_pedido()

### Community 87 - "get_jefes_en_otro_sector"
Cohesion: 0.33
Nodes (3): get_jefes_en_otro_sector(), get_users_by_ids(), _validar_jefes()

### Community 90 - "**Login y manejo de sesión**"
Cohesion: 0.40
Nodes (5): **Descripción**, **Login y manejo de sesión**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 91 - "test_paginacion_configurada_se_aplica_a_consultas_api"
Cohesion: 0.25
Nodes (4): actualizar_configuracion(), test_mantenimiento_exige_token_antes_del_bloqueo(), test_paginacion_configurada_se_aplica_a_consultas_api(), test_listado_respeta_paginacion_configurada()

### Community 95 - "crear_pedido"
Cohesion: 0.20
Nodes (5): obtener_estado_confirmado(), obtener_pedido_sector_fecha(), crear_pedido(), generar_fechas(), _respuesta_error()

### Community 96 - "MantenimientoView.vue"
Cohesion: 0.15
Nodes (4): Config, DevelopmentConfig, ProductionConfig, TestingConfig

### Community 97 - "tsconfig.json"
Cohesion: 0.40
Nodes (4): compilerOptions, paths, files, references

### Community 98 - "**Arquitectura de la aplicación frontend**"
Cohesion: 0.50
Nodes (4): **Arquitectura de la aplicación frontend**, **Descripción**, **Notas**, **Requerimientos funcionales**

### Community 99 - "**Layout y navegación**"
Cohesion: 0.50
Nodes (4): **Descripción**, **Layout y navegación**, **Notas**, **Requerimientos funcionales**

### Community 100 - "autorizar_pedido"
Cohesion: 0.07
Nodes (19): _agregar_rechazo(), ImportacionCsvError, importar_personal_csv(), import_file(), _archivo_csv(), _crear_catalogos(), test_importacion_completa_exitosa(), test_importacion_descarta_sector_de_residente() (+11 more)

### Community 101 - "AlertDialogContent.vue"
Cohesion: 0.40
Nodes (4): delegatedProps, emits, forwarded, props

### Community 103 - "Textarea.vue"
Cohesion: 0.40
Nodes (3): emits, modelValue, props

### Community 108 - "users/services.py"
Cohesion: 0.12
Nodes (10): hash_password(), obtener_sector_utilizable(), EmailAlreadyExistsError, find_rol_by_nombre(), find_user_by_dni(), find_user_by_email(), find_user_by_email_excluding(), crear_user() (+2 more)

### Community 109 - "_rechazar"
Cohesion: 0.11
Nodes (8): obtener_personal_por_ids(), obtener_solicitudes_del_periodo(), solicitudes_residentes_en_otros_sectores(), _ErrorPedido, _obtener_personal_valido(), _obtener_regulares_y_validar_duplicados(), _rechazar(), _validar_residentes_entre_sectores()

### Community 110 - "button/index.ts"
Cohesion: 0.11
Nodes (17): delegatedProps, props, delegatedProps, props, Props, props, buttonVariants, ButtonVariants (+9 more)

### Community 126 - "AlertDialog.vue"
Cohesion: 0.50
Nodes (3): emits, forwarded, props

### Community 127 - "CalendarHeadCell.vue"
Cohesion: 0.50
Nodes (3): delegatedProps, forwardedProps, props

### Community 130 - "CalendarHeading.vue"
Cohesion: 0.50
Nodes (3): delegatedProps, forwardedProps, props

### Community 131 - "**Pedidos de comidas**"
Cohesion: 0.10
Nodes (14): listar_tipos_personal(), listar_sectores_activos(), create(), delete(), edit(), _form_data(), import_page(), index() (+6 more)

### Community 132 - "ListadoAutorizaciones.vue"
Cohesion: 0.06
Nodes (33): Cantidades, catalogosCargando, catalogosError, comidas, conDatos, diaDeshabilitado(), dias, etiquetaDia() (+25 more)

### Community 134 - "web/__init__.py"
Cohesion: 0.09
Nodes (11): estado_mantenimiento(), autenticar_peticion_api(), decorate(), token_required(), wrapped(), register_api_blueprints(), register_hooks(), check_web_authentication() (+3 more)

### Community 140 - "test_seed_respeta_sector_previo_del_jefe_y_email_sin_mayusculas"
Cohesion: 0.32
Nodes (5): _get_or_create(), seed_database(), caso(), ensure(), persona()

### Community 141 - "http.ts"
Cohesion: 0.10
Nodes (7): ApiError, configurarHttp(), http, Manejadores, Parametros, Parametros, TipoResumen

### Community 144 - "test_alimentacion_crea_residente_y_comedor_no_modifica"
Cohesion: 0.33
Nodes (6): **Autorización de pedidos**, `GET /api/authorization-dates — fechas con pedidos registrados.`, `POST /api/authorizations/{request_id}/reject — motivo obligatorio y días anteriores.`, `POST /api/resident-lunches — generar los almuerzos de los residentes.`, `PUT /api/authorizations/{request_id} — cambios simultáneos sobre un pedido.`, `PUT /api/authorizations/{request_id} — corrección de autorizaciones y días anteriores.`

### Community 146 - "**Pedidos de comidas**"
Cohesion: 0.40
Nodes (5): **Pedidos de comidas**, `POST /api/requests — un pedido por sector y fecha.`, `POST /api/requests y PUT /api/requests/{request_id} — validación de residentes entre sectores.`, `POST, PUT y DELETE /api/requests — horario de corte y fechas pasadas.`, `POST y PUT /api/requests — criterio para determinar las excepciones.`

### Community 150 - "resumenes/services.py"
Cohesion: 0.09
Nodes (11): listar_pedidos_por_sector(), obtener_pedido_detalle(), obtener_sector_activo_de_jefe(), obtener_detalle_pedido(), obtener_pedidos(), validar_filtros_pedidos(), consultar_cantidades_comidas(), _comparar_cantidades() (+3 more)

### Community 154 - "users/validators.py"
Cohesion: 0.31
Nodes (4): _id_positivo(), _texto(), validar_alta_usuario(), validar_modificacion_usuario()

### Community 164 - "pedidos/queries.py"
Cohesion: 0.06
Nodes (23): listar_tipos_comida(), Autorizacion, Cupo, Estado, Pedido, Solicitud, TipoComida, _persistir_programacion() (+15 more)

## Knowledge Gaps
- **13 isolated node(s):** `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Diagrama/Recurso: favicon.webp` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1324 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **35 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `admin_required()` connect `admin_required` to `**Pedidos de comidas**`, `autorizar_pedido`, `test_resident_lunches_api.py`, `Template Jinja: templates/layout.html`, `test_tipos_comida_api.py`, `autorizacionService.ts`, `controllers/auth.py`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `BaseModel` (e.g. with `seed_database()` and `app()`) actually correct?**
  _`BaseModel` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `database.py` be split into smaller, more focused modules?**
  _Cohesion score 0.062038073908174694 - nodes in this community are weakly interconnected._
- **Why does `TipoMenu` connect `evaluar_retiro` to `database.py`, `catalogos/services.py`, `Personal`, `pedidos/queries.py`, `test_resident_lunches_api.py`, `autorizar_pedido`, `test_autorizaciones_detalle_api.py`, `personal/services.py`, `validar_tipo_menu`, `rechazar_pedido`, `configuracion/services.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Should `authorizations.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12380952380952381 - nodes in this community are weakly interconnected._
- **Why does `roles_required()` connect `roles_required` to `authorizations.py`, `catalogos/services.py`, `web/__init__.py`, `modificar_cupo`, `roles_required`, `resumenes/services.py`, `auth.ts`, `test_mantenimiento.py`, `entregas.py`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._