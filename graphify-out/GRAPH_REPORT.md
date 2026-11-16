# Graph Report - code  (2026-11-16)

## Corpus Check
- 242 files · ~104,249 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 10, .css 2, .example 1)

## Summary
- 2265 nodes · 4414 edges · 166 communities (95 shown, 71 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 204 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `aca70a4c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- database.py
- obtener_detalle_pedido_autorizacion
- catalogos/services.py
- test_personal_baja.py
- tipos_menu.py
- controllers/auth.py
- modificar_cupo
- ref_reka_ui
- test_cupos_api.py
- constants.py
- validar_configuracion
- ref_vueuse_core
- conftest.py
- test_users_controller.py
- auth.ts
- error.py
- test_sectores_jefes_web.py
- create_app
- test_sectores_jefes.py
- test_crear_tipo_menu_duplicado_inactivo_informa_estado
- authorizations/services.py
- _sesion
- **Ampliaciones de la API**
- authorizations/services.py
- web/__init__.py
- test_personal_import_web.py
- NativeSelect.vue
- _responder_resumen
- LoginView.vue
- modificar_pedido
- update
- controllers/sectores.py
- edit
- test_api_seguridad.py
- generar_fechas
- Input.vue
- ref_vueuse_core
- resumenes.py
- modificar_pedido
- serializar_usuario_api
- db
- Sector
- show_cupo
- pedidos/validators.py
- test_sectores_activo.py
- autorizacionService.ts
- validar_tipo_menu
- MantenimientoView.vue
- **Etapa 2**
- main.ts
- resumenes.py
- roles_required
- users/validators.py
- tipos_menu/validators.py
- me
- entregas/services.py
- layout.js
- configuracion/services.py
- TipoMenu
- periodos.ts
- router/index.ts
- personal/services.py
- PedidosView.vue
- authorizations/validators.py
- decorators.py
- _obtener_comidas_y_cupos
- tipos_menu.py
- **Módulo de Entrega de pedidos**
- test_configuracion_api.py
- test_configuracion_controller.py
- portal
- tsconfig.app.json
- admin_required
- _get_tipo_menu_or_404
- **Requisitos técnicos y pautas de trabajo**
- _obtener_comidas_y_cupos
- **Módulo de Carga de Pedidos**
- _ErrorPedido
- **Módulo de Autorización**
- **Reportes y Estadísticas**
- pedidos/validators.py
- CalendarGrid.vue
- **Login y manejo de sesión**
- **Pedidos de comidas**
- CalendarGridRow.vue
- obtener_estado_confirmado
- config.py
- tsconfig.json
- **Arquitectura de la aplicación frontend**
- **Layout y navegación**
- importar_personal_csv
- consultar_resumen_entregas
- listar_entregas
- obtener_solicitudes_del_periodo
- CalendarHeader.vue
- AGENTS.md: Reglas del Proyecto Ludovica y Rúbrica CRI-01..39
- test_token_sin_expiracion_es_rechazado
- auth/services.py
- pedidos/services.py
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
- test_api_sectores_es_json_y_conserva_inactivos
- serializar_personal
- get_tipo_menu_by_id
- .is_deleted
- .restore
- test_preflight_cors_no_ejecuta_operacion_ni_exige_token
- personal_admin.py
- ListadoAutorizaciones.vue
- test_mantenimiento_exige_token_antes_del_bloqueo
- autenticar_peticion_api
- test_produccion_requiere_secreto_de_entorno
- datos_api
- seed_database
- entregaService.ts
- **Autorización de pedidos**
- **Pedidos de comidas**
- resumenes/services.py
- listar_entregas
- obtener_entrega
- users/validators.py
- test_crear_y_modificar_tipo_menu
- obtener_personal_por_ids
- solicitudes_residentes_en_otros_sectores
- test_admin_solo_inicia_sesion_por_html
- test_token_con_firma_ajena_es_rechazado
- test_me_incluye_sector_del_jefe

## God Nodes (most connected - your core abstractions)
1. `roles_required()` - 52 edges
2. `BaseModel` - 44 edges
3. `admin_required()` - 42 edges
4. `User` - 35 edges
5. `Sector` - 32 edges
6. `TipoMenu` - 32 edges
7. `Personal` - 26 edges
8. `obtener_elementos_por_pagina()` - 22 edges
9. `TipoPersonal` - 18 edges
10. `Rol` - 18 edges

## Surprising Connections (you probably didn't know these)
- `headers()` --calls--> `generar_token_api()`  [INFERRED]
  admin/tests/conftest.py → admin/src/core/auth/services.py
- `preparar_pedido()` --calls--> `Estado`  [INFERRED]
  admin/tests/web/pedidos_fixture.py → admin/src/core/models/estado.py
- `preparar_pedido()` --calls--> `Personal`  [INFERRED]
  admin/tests/web/pedidos_fixture.py → admin/src/core/models/personal.py
- `preparar_pedido()` --calls--> `Sector`  [INFERRED]
  admin/tests/web/pedidos_fixture.py → admin/src/core/models/sector.py
- `preparar_pedido()` --calls--> `TipoMenu`  [INFERRED]
  admin/tests/web/pedidos_fixture.py → admin/src/core/models/tipo_menu.py

## Import Cycles
- 2-file cycle: `portal/src/components/ui/calendar/Calendar.vue -> portal/src/components/ui/calendar/index.ts -> portal/src/components/ui/calendar/Calendar.vue`
- 2-file cycle: `portal/src/components/ui/button/Button.vue -> portal/src/components/ui/button/index.ts -> portal/src/components/ui/button/Button.vue`

## Hyperedges (group relationships)
- **Interfaz Privada de Administración en Flask/Jinja** — admin_src_web_templates_layout_layout, admin_src_web_templates_users_index_index, admin_src_web_templates_sectores_index_index, admin_src_web_templates_personal_index_index [INFERRED 0.85]

## Communities (166 total, 71 thin omitted)

### Community 0 - "database.py"
Cohesion: 0.05
Nodes (20): BaseModel, CreationTimestampMixin, SoftDeleteMixin, Autorizacion, Estado, Operacion, Pedido, Permiso (+12 more)

### Community 1 - "obtener_detalle_pedido_autorizacion"
Cohesion: 0.18
Nodes (5): listar_fechas_autorizacion(), obtener_detalle_pedido_autorizacion(), get_authorization_detail(), list_authorization_dates(), list_authorizations()

### Community 2 - "catalogos/services.py"
Cohesion: 0.17
Nodes (4): listar_tipos_menu(), listar_tipos_personal(), obtener_tipos_menu(), obtener_tipos_personal()

### Community 4 - "test_personal_baja.py"
Cohesion: 0.06
Nodes (18): listar_tipos_comida(), obtener_tipos_comida(), Cupo, TipoComida, preparar_pedido(), test_registra_varias_comidas_por_persona_y_tercero(), test_carga_periodica_excluye_fechas_sin_registros_parciales(), test_crea_un_pedido_por_fecha_y_comidas_por_persona() (+10 more)

### Community 5 - "tipos_menu.py"
Cohesion: 0.12
Nodes (13): confirm_delete(), create(), delete(), edit(), _form_data(), _get_tipo_menu_or_404(), index(), new() (+5 more)

### Community 6 - "controllers/auth.py"
Cohesion: 0.09
Nodes (13): AuthError, IncorrectPasswordError, autenticar_api(), validar_credenciales(), AdminCannotUseApiError, UserBlockedError, UserError, UserIsNotAdminError (+5 more)

### Community 7 - "modificar_cupo"
Cohesion: 0.07
Nodes (15): listar_cupos(), max_cantidad_autorizada_o_entregada(), obtener_cupo(), obtener_cupo_por_id(), obtener_sector(), obtener_sector_activo_de_jefe(), obtener_tipo_comida(), crear_cupo() (+7 more)

### Community 8 - "ref_reka_ui"
Cohesion: 0.10
Nodes (13): props, emits, forwarded, props, delegatedProps, emits, forwarded, props (+5 more)

### Community 9 - "test_cupos_api.py"
Cohesion: 0.07
Nodes (18): _crear_cupo(), datos_cupo(), test_alimentacion_crea_cupo(), test_alimentacion_modifica_cupo(), test_alimentacion_y_comedor_obtienen_detalle(), test_cupo_inexistente_responde_404(), test_datos_invalidos_responden_400(), test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno() (+10 more)

### Community 10 - "constants.py"
Cohesion: 0.06
Nodes (13): _como_texto(), validar_filtros_personal(), _validar_id(), validar_id_recurso(), validar_personal(), validar_filtros_api(), index(), personnel() (+5 more)

### Community 11 - "validar_configuracion"
Cohesion: 0.12
Nodes (8): _normalizar_hora(), _normalizar_modo_mantenimiento(), validar_configuracion(), test_actualizar_configuracion_crea_fila_unica(), test_obtener_configuracion_no_crea_fila_si_falta(), test_validar_configuracion_acepta_paginacion_en_rango(), test_validar_configuracion_rechaza_paginacion_fuera_de_rango(), test_validar_configuracion_requiere_mensaje_si_mantenimiento_activo()

### Community 12 - "ref_vueuse_core"
Cohesion: 0.14
Nodes (10): delegatedProps, forwardedProps, props, delegatedProps, forwardedProps, props, delegatedProps, forwardedProps (+2 more)

### Community 13 - "conftest.py"
Cohesion: 0.24
Nodes (4): app(), bearer_headers(), headers(), password_hash_api()

### Community 14 - "test_users_controller.py"
Cohesion: 0.08
Nodes (16): _login_admin(), _login_jefe(), test_users_create_exitoso(), test_users_create_jefe_servicio_con_sector(), test_users_create_validaciones(), test_users_delete_administrador_rechazado(), test_users_edit_y_update(), test_users_index_filtros_y_orden() (+8 more)

### Community 16 - "auth.ts"
Cohesion: 0.21
Nodes (11): Rol, auth, router, login(), logout(), obtenerUsuarioActual(), RespuestaLogin, Usuario (+3 more)

### Community 17 - "error.py"
Cohesion: 0.15
Nodes (12): bad_request(), _build_response(), conflict(), forbidden(), http_exception(), HTTPError, internal_server_error(), method_not_allowed() (+4 more)

### Community 19 - "test_sectores_jefes_web.py"
Cohesion: 0.06
Nodes (27): get_configuracion(), estado_mantenimiento(), es_ruta_bloqueable(), bloquear_api_en_mantenimiento(), _guardar(), _sesion(), test_administrador_guarda_el_mensaje(), test_el_mensaje_guardado_se_muestra_en_el_formulario() (+19 more)

### Community 20 - "create_app"
Cohesion: 0.14
Nodes (7): ensure_created(), init_app(), reset_db(), create_app(), reset_db(), seed_db(), _error_conexion_bd()

### Community 21 - "test_sectores_jefes.py"
Cohesion: 0.07
Nodes (20): _entero_positivo(), validar_filtros_listado(), _crear_jefe(), test_alta_sector_informa_error_en_activo(), test_filtro_activo_distingue_sectores(), test_sector_con_jefe_activo_no_se_desactiva_ni_retira(), test_sector_con_jefe_inactivo_se_desactiva_conservando_asociacion(), test_seed_funciona_con_sector_activo() (+12 more)

### Community 23 - "authorizations/services.py"
Cohesion: 0.09
Nodes (19): _condiciones_pedidos_autorizacion(), contar_pedidos_por_fecha_y_estado(), listar_fechas_con_pedidos(), listar_pedidos_para_autorizacion(), listar_solicitudes_activas(), obtener_datos_generales_pedido(), obtener_detalle_para_autorizacion(), obtener_estado_por_nombre() (+11 more)

### Community 25 - "_sesion"
Cohesion: 0.11
Nodes (11): _activar(), _guardar_desde_settings(), _sesion(), test_activar_bloquea_la_api_con_el_mensaje(), test_activar_sin_mensaje_muestra_error_y_no_bloquea(), test_desactivar_restablece_el_funcionamiento(), test_el_administrador_sigue_operando_en_mantenimiento(), test_mantenimiento_bloquea_a_los_roles_operativos() (+3 more)

### Community 26 - "**Ampliaciones de la API**"
Cohesion: 0.13
Nodes (15): **Ampliaciones de la API**, **Autenticación**, **Cupos por sector**, **Entregas**, **Exportaciones**, `GET /api/authorized-meals y GET /api/summaries/* — exportación a CSV.`, `GET /api/configuration — consultar parámetros generales necesarios para las interfaces.`, `GET /api/personnel, GET /api/personnel/{person_id} y GET /api/sectors/{sector_id}/personnel — sector actual en lugar de asignación vigente.` (+7 more)

### Community 27 - "authorizations/services.py"
Cohesion: 0.06
Nodes (34): crearCupo(), listarCupos(), modificarCupo(), validarCupo(), cantidad, cantidadEditada, cargando, cargarCupos() (+26 more)

### Community 28 - "web/__init__.py"
Cohesion: 0.15
Nodes (3): register_api_blueprints(), register_blueprints(), register_mantenimiento()

### Community 29 - "test_personal_import_web.py"
Cohesion: 0.17
Nodes (8): _crear_catalogos(), _csv(), _sesion_admin(), test_api_importacion_requiere_administrador(), test_importacion_administrativa_no_se_expone_en_api(), test_pantalla_html_identifica_personas_no_importadas(), test_pantalla_html_muestra_informe(), test_pantalla_html_muestra_listado_y_alta()

### Community 31 - "NativeSelect.vue"
Cohesion: 0.20
Nodes (6): delegatedProps, emit, modelValue, props, props, props

### Community 33 - "_responder_resumen"
Cohesion: 0.13
Nodes (7): test_cabecera_invalida_responde_401(), test_claims_invalidos_no_producen_500(), test_id_fuera_de_rango_no_llega_a_base(), test_login_operativo_permite_usar_token_sin_cookie(), test_login_rechaza_cuerpos_invalidos_sin_excepciones(), test_personal_rechaza_filtros_invalidos(), test_token_no_habilita_usuario_retirado()

### Community 34 - "LoginView.vue"
Cohesion: 0.15
Nodes (11): ApiError, auth, email, errores, ingresando, mensajeError, mostrarPassword, password (+3 more)

### Community 35 - "modificar_pedido"
Cohesion: 0.25
Nodes (4): obtener_pedido_por_id(), pedido_tiene_historial(), delete_pedido(), _validar_fechas_disponibles()

### Community 36 - "update"
Cohesion: 0.05
Nodes (37): Botón fantasma (contorno sobre oscuro), Botón principal relleno (Menta), Botón principal sobre fondo claro (Verde Ludovica), Cifra destacada (resumen), Componentes, Continuidad con la administración, Contrastes verificados (WCAG 2.1), Elevación (+29 more)

### Community 37 - "controllers/sectores.py"
Cohesion: 0.12
Nodes (13): confirm_delete(), create(), delete(), edit(), _form_data(), _get_sector_or_404(), index(), new() (+5 more)

### Community 38 - "edit"
Cohesion: 0.11
Nodes (9): obtener_configuracion(), serializar_configuracion(), show(), _configuracion_a_form(), edit(), _form_data(), _render_form(), update() (+1 more)

### Community 39 - "test_api_seguridad.py"
Cohesion: 0.09
Nodes (10): test_alimentacion_crea_residente_y_comedor_no_modifica(), test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt(), test_catalogos_devuelven_datos_completos(), test_error_http_no_previsto_tambien_es_json(), test_jefe_crea_en_su_sector_y_no_crea_residentes(), test_jefe_no_modifica_ajenos_residentes_ni_traslada(), test_jefe_no_puede_consultar_catalogo_de_sectores(), test_logout_revoca_token_en_base() (+2 more)

### Community 41 - "Input.vue"
Cohesion: 0.19
Nodes (5): emits, modelValue, props, delegatedProps, props

### Community 42 - "ref_vueuse_core"
Cohesion: 0.11
Nodes (14): delegatedProps, props, delegatedProps, forwardedProps, props, delegatedProps, forwardedProps, props (+6 more)

### Community 43 - "resumenes.py"
Cohesion: 0.16
Nodes (8): consultar_comidas_autorizadas(), listar_comidas_autorizadas(), obtener_comidas_autorizadas_persona(), _serializar_comida(), _serializar_persona(), _serializar_totales(), index_comidas_autorizadas(), show_comidas_autorizadas()

### Community 44 - "modificar_pedido"
Cohesion: 0.14
Nodes (11): props, props, props, props, props, delegatedProps, props, props (+3 more)

### Community 45 - "serializar_usuario_api"
Cohesion: 0.11
Nodes (7): serializar_usuario_api(), me(), create_personal_route(), index_personal(), show_personal(), soft_delete_personal_route(), update_personal_route()

### Community 46 - "db"
Cohesion: 0.15
Nodes (12): environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+4 more)

### Community 47 - "Sector"
Cohesion: 0.08
Nodes (15): Sector, get_jefes_en_otro_sector(), get_sector_by_id(), get_sector_by_nombre(), get_users_by_ids(), listar_jefes_servicio(), listar_sectores(), tiene_asociaciones() (+7 more)

### Community 48 - "show_cupo"
Cohesion: 0.15
Nodes (5): serializar_cupo(), create_quota(), index(), show_cupo(), update_quota()

### Community 49 - "pedidos/validators.py"
Cohesion: 0.10
Nodes (20): aliases, components, composables, lib, ui, utils, font, iconLibrary (+12 more)

### Community 50 - "test_sectores_activo.py"
Cohesion: 0.09
Nodes (23): generarAlmuerzosResidentes(), listarPersonal(), listarTiposPersonal(), validarPeriodo(), cargando, cargarResidentes(), confirmar(), desde (+15 more)

### Community 51 - "autorizacionService.ts"
Cohesion: 0.23
Nodes (8): cargarCatalogos(), listarSectores(), listarTiposComida(), listarTiposMenu(), listarTodosLosSectores(), Parametros, cargarCatalogos(), cargarCatalogos()

### Community 52 - "validar_tipo_menu"
Cohesion: 0.12
Nodes (9): get_tipo_menu_by_nombre(), crear_tipo_menu(), modificar_tipo_menu(), validar_tipo_menu(), test_validar_tipo_menu_datos_validos(), test_validar_tipo_menu_estado_invalido(), test_validar_tipo_menu_inactivo(), test_validar_tipo_menu_nombre_demasiado_largo() (+1 more)

### Community 53 - "MantenimientoView.vue"
Cohesion: 0.20
Nodes (8): tema, alternar(), leerPreferencia(), PreferenciaTema, useTemaStore, config, route, router

### Community 54 - "**Etapa 2**"
Cohesion: 0.20
Nodes (10): **Descripción**, **Descripción**, **Diseño responsive y accesibilidad**, **Etapa 2**, **Manejo de errores y validaciones**, **Modo mantenimiento y configuración**, **Notas**, **Requerimientos funcionales** (+2 more)

### Community 55 - "main.ts"
Cohesion: 0.09
Nodes (17): configurarHttp(), http, Manejadores, ETIQUETAS, store, app, auth, config (+9 more)

### Community 56 - "resumenes.py"
Cohesion: 0.12
Nodes (10): agrupar_totales(), _celda(), generar_csv(), obtener_totales(), validar_filtros_exportacion(), validar_filtros_resumen(), _responder_resumen(), resumen_autorizaciones() (+2 more)

### Community 57 - "roles_required"
Cohesion: 0.05
Nodes (15): obtener_resumen_entregas(), reject_request(), update_authorization(), meal_types(), menu_types(), personnel_types(), roles_required(), create_entrega() (+7 more)

### Community 58 - "users/validators.py"
Cohesion: 0.25
Nodes (4): _rutas_api(), test_api_siempre_responde_json_y_no_expone_formularios(), test_cookie_administrativa_no_autentica_la_api(), test_toda_la_api_exige_bearer_antes_de_procesar_datos()

### Community 59 - "tipos_menu/validators.py"
Cohesion: 0.25
Nodes (3): _entero_positivo(), validar_filtros_listado(), test_validar_filtros_listado()

### Community 61 - "entregas/services.py"
Cohesion: 0.13
Nodes (11): bloquear_solicitudes_autorizadas(), _condiciones_comidas_autorizadas(), _agrupar_personas(), _datos_persona(), obtener_detalle_entrega(), registrar_entrega(), _responsable(), serializar_entrega() (+3 more)

### Community 62 - "layout.js"
Cohesion: 0.31
Nodes (4): guardarPreferencia(), isSidebarHidden(), setSidebarHidden(), syncDesktopToggle()

### Community 63 - "configuracion/services.py"
Cohesion: 0.07
Nodes (12): _configuracion_por_defecto(), obtener_elementos_por_pagina(), TimestampMixin, Configuracion, _hay_jefes_nuevos(), modificar_sector(), obtener_listado_sectores(), obtener_sector_utilizable() (+4 more)

### Community 64 - "TipoMenu"
Cohesion: 0.06
Nodes (18): TipoMenu, contar_personal_asociado(), contar_solicitudes_asociadas(), get_tipo_menu_by_id(), listar_tipos_menu(), tiene_asociaciones(), evaluar_retiro(), obtener_tipo_menu() (+10 more)

### Community 65 - "periodos.ts"
Cohesion: 0.17
Nodes (19): anterior, asegurarVentana(), cargarFechas(), mesVisible, rango, siguiente, tituloPeriodo, aFecha() (+11 more)

### Community 66 - "router/index.ts"
Cohesion: 0.15
Nodes (11): ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION, ROLES_OPERATIVOS, RUTA_INICIAL, auth, OPCIONES, router (+3 more)

### Community 67 - "personal/services.py"
Cohesion: 0.09
Nodes (17): Personal, TipoPersonal, find_personal_by_id(), get_personal_by_dni(), get_personal_by_dni_excluyendo_id(), get_tipo_personal_by_id(), listar_personal(), _catalogos_para_importacion() (+9 more)

### Community 68 - "PedidosView.vue"
Cohesion: 0.05
Nodes (44): buscarPersonal(), crearPersonal(), eliminarPersonal(), listarTiposMenu(), listarTiposPersonal(), modificarPersonal(), Parametros, abrirAlta() (+36 more)

### Community 69 - "authorizations/validators.py"
Cohesion: 0.09
Nodes (14): _validar_fecha(), validar_filtros_autorizacion(), validar_filtros_fechas_autorizacion(), validar_filtros_listado_autorizacion(), _validar_id(), validar_fecha_comidas_persona(), validar_filtros_comidas_autorizadas(), listar_entregas() (+6 more)

### Community 71 - "_obtener_comidas_y_cupos"
Cohesion: 0.19
Nodes (4): _validar_id_persona(), validar_generacion(), test_rango_y_exclusiones_validos(), test_rechaza_entradas_invalidas()

### Community 72 - "tipos_menu.py"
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

### Community 78 - "admin_required"
Cohesion: 0.13
Nodes (12): create(), delete(), edit(), _form_data(), index(), new(), _render_form(), toggle_block() (+4 more)

### Community 79 - "_get_tipo_menu_or_404"
Cohesion: 0.09
Nodes (18): exportarAutorizaciones(), cargando, catalogosError, comida, comidas, condicion, descargar(), desde (+10 more)

### Community 80 - "**Requisitos técnicos y pautas de trabajo**"
Cohesion: 0.33
Nodes (5): 1 Requisitos técnicos, 2 Pautas de trabajo y entrega, 3 Información del servidor, Aclaraciones del 2/11, **Requisitos técnicos y pautas de trabajo**

### Community 81 - "_obtener_comidas_y_cupos"
Cohesion: 0.40
Nodes (3): bloquear_cupos(), obtener_comidas_por_nombre(), _obtener_comidas_y_cupos()

### Community 82 - "**Módulo de Carga de Pedidos**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Módulo de Carga de Pedidos**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 84 - "**Módulo de Autorización**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Módulo de Autorización**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 85 - "**Reportes y Estadísticas**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Notas**, **Permisos**, **Reportes y Estadísticas**, **Requerimientos funcionales**

### Community 86 - "pedidos/validators.py"
Cohesion: 0.18
Nodes (7): _validar_comidas(), validar_datos_pedido(), _validar_excluidos(), _validar_fecha_iso(), validar_filtros_pedidos(), _validar_personas(), validar_reemplazo_pedido()

### Community 87 - "CalendarGrid.vue"
Cohesion: 0.50
Nodes (3): delegatedProps, forwardedProps, props

### Community 90 - "**Login y manejo de sesión**"
Cohesion: 0.40
Nodes (5): **Descripción**, **Login y manejo de sesión**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 91 - "**Pedidos de comidas**"
Cohesion: 0.33
Nodes (3): actualizar_configuracion(), test_mantenimiento_exige_token_antes_del_bloqueo(), test_paginacion_configurada_se_aplica_a_consultas_api()

### Community 93 - "CalendarGridRow.vue"
Cohesion: 0.50
Nodes (3): delegatedProps, forwardedProps, props

### Community 96 - "config.py"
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

### Community 100 - "importar_personal_csv"
Cohesion: 0.14
Nodes (10): _agregar_rechazo(), ImportacionCsvError, importar_personal_csv(), _archivo_csv(), _crear_catalogos(), test_importacion_completa_exitosa(), test_importacion_descarta_sector_de_residente(), test_importacion_parcial_reporta_cada_rechazo() (+2 more)

### Community 104 - "CalendarHeader.vue"
Cohesion: 0.50
Nodes (3): delegatedProps, forwardedProps, props

### Community 108 - "auth/services.py"
Cohesion: 0.05
Nodes (31): token_esta_revocado(), _autenticar(), autenticar_admin(), _check_password(), generar_token_api(), hash_password(), revocar_token_api(), verificar_token_api() (+23 more)

### Community 109 - "pedidos/services.py"
Cohesion: 0.19
Nodes (11): obtener_solicitudes_por_pedido(), crear_pedido(), modificar_pedido(), _obtener_personal_valido(), _obtener_regulares_y_validar_duplicados(), _obtener_sector(), _personas_por_comida(), _rechazar() (+3 more)

### Community 110 - "button/index.ts"
Cohesion: 0.14
Nodes (13): Props, props, buttonVariants, ButtonVariants, delegatedProps, forwardedProps, props, delegatedProps (+5 more)

### Community 131 - "personal_admin.py"
Cohesion: 0.08
Nodes (20): listar_sectores_activos(), create(), delete(), edit(), _form_data(), import_file(), import_page(), index() (+12 more)

### Community 132 - "ListadoAutorizaciones.vue"
Cohesion: 0.04
Nodes (50): [DefineMonthTemplate, ReuseMonthTemplate], [DefineYearTemplate, ReuseYearTemplate], delegatedProps, emits, formatter, forwarded, placeholder, props (+42 more)

### Community 134 - "autenticar_peticion_api"
Cohesion: 0.22
Nodes (6): autenticar_peticion_api(), decorate(), token_required(), wrapped(), register_hooks(), check_web_authentication()

### Community 140 - "seed_database"
Cohesion: 0.32
Nodes (5): _get_or_create(), seed_database(), caso(), ensure(), persona()

### Community 144 - "**Autorización de pedidos**"
Cohesion: 0.33
Nodes (6): **Autorización de pedidos**, `GET /api/authorization-dates — fechas con pedidos registrados.`, `POST /api/authorizations/{request_id}/reject — motivo obligatorio y días anteriores.`, `POST /api/resident-lunches — generar los almuerzos de los residentes.`, `PUT /api/authorizations/{request_id} — cambios simultáneos sobre un pedido.`, `PUT /api/authorizations/{request_id} — corrección de autorizaciones y días anteriores.`

### Community 146 - "**Pedidos de comidas**"
Cohesion: 0.40
Nodes (5): **Pedidos de comidas**, `POST /api/requests — un pedido por sector y fecha.`, `POST /api/requests y PUT /api/requests/{request_id} — validación de residentes entre sectores.`, `POST, PUT y DELETE /api/requests — horario de corte y fechas pasadas.`, `POST y PUT /api/requests — criterio para determinar las excepciones.`

### Community 150 - "resumenes/services.py"
Cohesion: 0.10
Nodes (10): listar_pedidos_por_sector(), obtener_pedido_detalle(), obtener_sector_activo_de_jefe(), obtener_detalle_pedido(), obtener_pedidos(), consultar_cantidades_comidas(), _comparar_cantidades(), obtener_resumen_comidas() (+2 more)

### Community 154 - "users/validators.py"
Cohesion: 0.31
Nodes (4): _id_positivo(), _texto(), validar_alta_usuario(), validar_modificacion_usuario()

## Knowledge Gaps
- **13 isolated node(s):** `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Diagrama/Recurso: favicon.webp` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1217 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **71 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `roles_required()` connect `roles_required` to `obtener_detalle_pedido_autorizacion`, `authorizations/validators.py`, `controllers/auth.py`, `autenticar_peticion_api`, `constants.py`, `resumenes.py`, `serializar_usuario_api`, `show_cupo`, `resumenes/services.py`, `resumenes.py`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **What connects `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `database.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0533988533988534 - nodes in this community are weakly interconnected._
- **Why does `SoftDeleteMixin` connect `database.py` to `.restore`, `personal/services.py`, `auth/services.py`, `Sector`, `.is_deleted`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `test_personal_baja.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Why does `obtener_elementos_por_pagina()` connect `configuracion/services.py` to `personal/services.py`, `authorizations/validators.py`, `modificar_cupo`, `constants.py`, `resumenes.py`, `auth/services.py`, `pedidos/services.py`, `test_sectores_jefes_web.py`, `resumenes/services.py`, `authorizations/services.py`, `entregas/services.py`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `tipos_menu.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1168091168091168 - nodes in this community are weakly interconnected._