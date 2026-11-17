# Graph Report - code  (2026-11-16)

## Corpus Check
- 242 files · ~104,249 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 10, .css 2, .example 1)

## Summary
- 2241 nodes · 4435 edges · 152 communities (108 shown, 44 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 202 edges (avg confidence: 0.91)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2bd3bcf7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- database.py
- authorizations/validators.py
- catalogos/services.py
- Rol
- test_personal_baja.py
- tipos_menu.py
- controllers/auth.py
- modificar_cupo
- ref_reka_ui
- test_cupos_api.py
- roles_required
- validar_configuracion
- ref_vueuse_core
- conftest.py
- test_users_controller.py
- Calendar.vue
- auth.ts
- error.py
- solicitud.py
- test_sectores_jefes_web.py
- create_app
- test_sectores_jefes.py
- resumen_autorizaciones
- authorizations/services.py
- test_sectores_activo.py
- _sesion
- **Ampliaciones de la API**
- authorizations/services.py
- ref_vueuse_core
- test_personal_import_web.py
- asegurarVentana
- NativeSelect.vue
- crear_personal
- _responder_resumen
- LoginView.vue
- modificar_pedido
- update
- controllers/sectores.py
- edit
- test_api_seguridad.py
- MantenimientoView.vue
- Input.vue
- ref_vueuse_core
- _error_conexion_bd
- modificar_pedido
- obtener_sector_activo_de_jefe
- db
- Sector
- router
- pedidos/validators.py
- test_sectores_activo.py
- autorizacionService.ts
- test_tipos_menu.py
- MantenimientoView.vue
- **Etapa 2**
- main.ts
- resumenes.py
- SelectContent.vue
- users/validators.py
- resumenes/services.py
- me
- SoftDeleteMixin
- layout.js
- configuracion/services.py
- TipoMenu
- periodos.ts
- router/index.ts
- personal/queries.py
- PedidosView.vue
- entregas/services.py
- obtener_sector_utilizable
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
- formatearFecha
- **Login y manejo de sesión**
- test_paginacion_configurada_se_aplica_a_consultas_api
- soft_delete_personal
- crear_pedido
- config.py
- tsconfig.json
- **Arquitectura de la aplicación frontend**
- **Layout y navegación**
- importar_personal_csv
- entregas/queries.py
- listar_entregas
- TokenRevocado
- CalendarHeader.vue
- AGENTS.md: Reglas del Proyecto Ludovica y Rúbrica CRI-01..39
- test_token_sin_expiracion_es_rechazado
- users/services.py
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
- test_personal_import_web.py
- personal/services.py
- API REST para interfaces operativas de Vue.js con Autenticación Bearer
- .is_deleted
- test_tipos_menu_controller.py
- test_preflight_cors_no_ejecuta_operacion_ni_exige_token
- personal_admin.py
- ListadoAutorizaciones.vue
- test_mantenimiento_exige_token_antes_del_bloqueo
- autenticar_peticion_api
- test_catalogos_devuelven_datos_completos
- test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt
- test_sesion_adulterada_no_cambia_identidad_del_token
- test_jefe_no_puede_consultar_catalogo_de_sectores
- test_error_http_no_previsto_tambien_es_json
- seed_database
- http.ts
- test_jefe_no_modifica_ajenos_residentes_ni_traslada
- test_mantenimiento_exige_token_antes_del_bloqueo
- **Autorización de pedidos**
- **Pedidos de comidas**
- obtener_pedidos
- users/validators.py
- resident_lunches/queries.py
- test_admin_solo_inicia_sesion_por_html
- test_token_con_firma_ajena_es_rechazado
- test_me_incluye_sector_del_jefe

## God Nodes (most connected - your core abstractions)
1. `roles_required()` - 52 edges
2. `BaseModel` - 45 edges
3. `admin_required()` - 42 edges
4. `TipoMenu` - 37 edges
5. `User` - 35 edges
6. `Sector` - 32 edges
7. `Personal` - 26 edges
8. `obtener_elementos_por_pagina()` - 22 edges
9. `TipoComida` - 20 edges
10. `TipoPersonal` - 20 edges

## Surprising Connections (you probably didn't know these)
- `headers()` --calls--> `generar_token_api()`  [INFERRED]
  admin/tests/conftest.py → admin/src/core/auth/services.py
- `token_esta_revocado()` --uses--> `TokenRevocado`  [INFERRED]
  admin/src/core/auth/queries.py → admin/src/core/models/token_revocado.py
- `password_hash_api()` --calls--> `hash_password()`  [INFERRED]
  admin/tests/conftest.py → admin/src/core/auth/services.py
- `listar_tipos_menu()` --uses--> `TipoMenu`  [INFERRED]
  admin/src/core/catalogos/queries.py → admin/src/core/models/tipo_menu.py
- `listar_tipos_personal()` --uses--> `TipoPersonal`  [INFERRED]
  admin/src/core/catalogos/queries.py → admin/src/core/models/tipo_personal.py

## Import Cycles
- 2-file cycle: `portal/src/components/ui/calendar/Calendar.vue -> portal/src/components/ui/calendar/index.ts -> portal/src/components/ui/calendar/Calendar.vue`
- 2-file cycle: `portal/src/components/ui/button/Button.vue -> portal/src/components/ui/button/index.ts -> portal/src/components/ui/button/Button.vue`

## Hyperedges (group relationships)
- **Interfaz Privada de Administración en Flask/Jinja** — admin_src_web_templates_layout_layout, admin_src_web_templates_users_index_index, admin_src_web_templates_sectores_index_index, admin_src_web_templates_personal_index_index [INFERRED 0.85]

## Communities (152 total, 44 thin omitted)

### Community 0 - "database.py"
Cohesion: 0.08
Nodes (8): BaseModel, CreationTimestampMixin, TimestampMixin, Operacion, Permiso, ProgramacionPedido, TipoOperacion, Circuito de Gestión de Comidas: Solicitud, Autorización y Entrega

### Community 1 - "authorizations/validators.py"
Cohesion: 0.09
Nodes (11): resumir_solicitudes_por_pedido(), serializar_listado_autorizaciones(), listar_fechas_autorizacion(), listar_pedidos_autorizacion(), obtener_detalle_pedido_autorizacion(), validar_decisiones_autorizacion(), validar_filtros_fechas_autorizacion(), validar_filtros_listado_autorizacion() (+3 more)

### Community 2 - "catalogos/services.py"
Cohesion: 0.20
Nodes (3): obtener_tipos_comida(), obtener_tipos_menu(), obtener_tipos_personal()

### Community 3 - "Rol"
Cohesion: 0.08
Nodes (11): Rol, usuarios_api(), _crear_jefe(), test_sector_con_jefe_activo_no_se_desactiva_ni_retira(), test_sector_con_jefe_inactivo_se_desactiva_conservando_asociacion(), _cliente_autenticado(), test_comedor_no_puede_dar_de_baja(), test_jefe_sin_sector_no_puede_dar_de_baja() (+3 more)

### Community 4 - "test_personal_baja.py"
Cohesion: 0.22
Nodes (4): test_baja_con_historial_desactiva_sin_ocultar(), test_baja_sin_historial_es_logica(), test_baja_sin_sesion_responde_401_antes_de_buscar(), test_jefe_no_puede_retirar_personal_ajeno_ni_residentes()

### Community 5 - "tipos_menu.py"
Cohesion: 0.09
Nodes (16): _entero_positivo(), validar_filtros_listado(), confirm_delete(), create(), delete(), edit(), _form_data(), _get_tipo_menu_or_404() (+8 more)

### Community 6 - "controllers/auth.py"
Cohesion: 0.06
Nodes (25): AuthError, IncorrectPasswordError, token_esta_revocado(), _autenticar(), autenticar_admin(), autenticar_api(), _check_password(), generar_token_api() (+17 more)

### Community 7 - "modificar_cupo"
Cohesion: 0.06
Nodes (16): max_cantidad_autorizada_o_entregada(), obtener_cupo(), obtener_cupo_por_id(), obtener_sector(), obtener_sector_activo_de_jefe(), obtener_tipo_comida(), crear_cupo(), modificar_cupo() (+8 more)

### Community 8 - "ref_reka_ui"
Cohesion: 0.12
Nodes (12): props, emits, forwarded, props, props, props, delegatedProps, forwardedProps (+4 more)

### Community 9 - "test_cupos_api.py"
Cohesion: 0.07
Nodes (18): _crear_cupo(), datos_cupo(), test_alimentacion_crea_cupo(), test_alimentacion_modifica_cupo(), test_alimentacion_y_comedor_obtienen_detalle(), test_cupo_inexistente_responde_404(), test_datos_invalidos_responden_400(), test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno() (+10 more)

### Community 10 - "roles_required"
Cohesion: 0.04
Nodes (22): serializar_usuario_api(), validar_filtros_personal(), validar_id_recurso(), me(), meal_types(), menu_types(), personnel_types(), show_cupo() (+14 more)

### Community 11 - "validar_configuracion"
Cohesion: 0.12
Nodes (8): _normalizar_hora(), _normalizar_modo_mantenimiento(), validar_configuracion(), test_actualizar_configuracion_crea_fila_unica(), test_obtener_configuracion_no_crea_fila_si_falta(), test_validar_configuracion_acepta_paginacion_en_rango(), test_validar_configuracion_rechaza_paginacion_fuera_de_rango(), test_validar_configuracion_requiere_mensaje_si_mantenimiento_activo()

### Community 12 - "ref_vueuse_core"
Cohesion: 0.12
Nodes (11): delegatedProps, forwardedProps, props, props, delegatedProps, forwardedProps, props, delegatedProps (+3 more)

### Community 13 - "conftest.py"
Cohesion: 0.24
Nodes (4): app(), bearer_headers(), headers(), password_hash_api()

### Community 14 - "test_users_controller.py"
Cohesion: 0.08
Nodes (16): _login_admin(), _login_jefe(), test_users_create_exitoso(), test_users_create_jefe_servicio_con_sector(), test_users_create_validaciones(), test_users_delete_administrador_rechazado(), test_users_edit_y_update(), test_users_index_filtros_y_orden() (+8 more)

### Community 15 - "Calendar.vue"
Cohesion: 0.08
Nodes (9): [DefineMonthTemplate, ReuseMonthTemplate], [DefineYearTemplate, ReuseYearTemplate], delegatedProps, emits, formatter, forwarded, placeholder, props (+1 more)

### Community 16 - "auth.ts"
Cohesion: 0.21
Nodes (11): Rol, auth, router, login(), logout(), obtenerUsuarioActual(), RespuestaLogin, Usuario (+3 more)

### Community 17 - "error.py"
Cohesion: 0.13
Nodes (12): bad_request(), _build_response(), conflict(), forbidden(), http_exception(), HTTPError, internal_server_error(), method_not_allowed() (+4 more)

### Community 18 - "solicitud.py"
Cohesion: 0.13
Nodes (8): _condiciones_pedidos_autorizacion(), contar_pedidos_por_fecha_y_estado(), listar_fechas_con_pedidos(), listar_pedidos_para_autorizacion(), listar_tipos_comida(), listar_tipos_menu(), TipoComida, test_catalogo_comidas_y_permisos()

### Community 19 - "test_sectores_jefes_web.py"
Cohesion: 0.07
Nodes (23): get_configuracion(), _guardar(), _sesion(), test_administrador_guarda_el_mensaje(), test_el_mensaje_guardado_se_muestra_en_el_formulario(), test_el_mensaje_se_guarda_sin_espacios_en_los_extremos(), test_formulario_valida_en_cliente_el_mensaje_obligatorio(), test_modificar_un_mensaje_existente() (+15 more)

### Community 20 - "create_app"
Cohesion: 0.17
Nodes (5): ensure_created(), init_app(), register_blueprints(), create_app(), test_produccion_requiere_secreto_de_entorno()

### Community 21 - "test_sectores_jefes.py"
Cohesion: 0.16
Nodes (12): _asignar(), _crear_sector(), _crear_usuarios(), test_asigna_un_jefe_sin_sector_a_sector_activo(), test_asigna_varios_jefes_al_mismo_sector(), test_reactivar_y_asignar_en_el_mismo_envio(), test_rechaza_jefe_activo_en_sector_inactivo(), test_rechaza_jefe_asociado_a_otro_sector() (+4 more)

### Community 22 - "resumen_autorizaciones"
Cohesion: 0.13
Nodes (7): _comparar_cantidades(), obtener_resumen_comidas(), validar_filtros_resumen(), _responder_resumen(), resumen_autorizaciones(), resumen_entregas(), resumen_pedidos()

### Community 23 - "authorizations/services.py"
Cohesion: 0.09
Nodes (13): listar_solicitudes_activas(), obtener_datos_generales_pedido(), obtener_detalle_para_autorizacion(), obtener_estado_por_nombre(), obtener_pedido_activo(), obtener_ultima_autorizacion(), pedido_tiene_autorizaciones_positivas(), serializar_detalle_autorizacion() (+5 more)

### Community 24 - "test_sectores_activo.py"
Cohesion: 0.15
Nodes (5): _entero_positivo(), validar_filtros_api(), validar_filtros_listado(), test_alta_sector_informa_error_en_activo(), test_filtro_activo_distingue_sectores()

### Community 25 - "_sesion"
Cohesion: 0.08
Nodes (16): estado_mantenimiento(), es_ruta_bloqueable(), bloquear_api_en_mantenimiento(), _activar(), client(), _guardar_desde_settings(), _sesion(), test_activar_bloquea_la_api_con_el_mensaje() (+8 more)

### Community 26 - "**Ampliaciones de la API**"
Cohesion: 0.13
Nodes (15): **Ampliaciones de la API**, **Autenticación**, **Cupos por sector**, **Entregas**, **Exportaciones**, `GET /api/authorized-meals y GET /api/summaries/* — exportación a CSV.`, `GET /api/configuration — consultar parámetros generales necesarios para las interfaces.`, `GET /api/personnel, GET /api/personnel/{person_id} y GET /api/sectors/{sector_id}/personnel — sector actual en lugar de asignación vigente.` (+7 more)

### Community 27 - "authorizations/services.py"
Cohesion: 0.06
Nodes (34): crearCupo(), listarCupos(), modificarCupo(), validarCupo(), cantidad, cantidadEditada, cargando, cargarCupos() (+26 more)

### Community 28 - "ref_vueuse_core"
Cohesion: 0.17
Nodes (7): delegatedProps, forwardedProps, props, delegatedProps, props, delegatedProps, props

### Community 29 - "test_personal_import_web.py"
Cohesion: 0.18
Nodes (7): _crear_catalogos(), _csv(), _sesion_admin(), test_importacion_administrativa_no_se_expone_en_api(), test_pantalla_html_identifica_personas_no_importadas(), test_pantalla_html_muestra_informe(), test_pantalla_html_muestra_listado_y_alta()

### Community 30 - "asegurarVentana"
Cohesion: 0.20
Nodes (11): aplicarFiltros(), asegurarVentana(), cambiarVista(), cargarFechas(), cargarPedidos(), elegirDia(), irA(), limpiarFiltros() (+3 more)

### Community 31 - "NativeSelect.vue"
Cohesion: 0.20
Nodes (6): delegatedProps, emit, modelValue, props, props, props

### Community 32 - "crear_personal"
Cohesion: 0.24
Nodes (5): crear_personal(), crear_personal_operativo(), _como_texto(), _validar_id(), validar_personal()

### Community 33 - "_responder_resumen"
Cohesion: 0.13
Nodes (7): test_cabecera_invalida_responde_401(), test_claims_invalidos_no_producen_500(), test_id_fuera_de_rango_no_llega_a_base(), test_login_operativo_permite_usar_token_sin_cookie(), test_login_rechaza_cuerpos_invalidos_sin_excepciones(), test_personal_rechaza_filtros_invalidos(), test_token_no_habilita_usuario_retirado()

### Community 34 - "LoginView.vue"
Cohesion: 0.17
Nodes (10): auth, email, errores, ingresando, mensajeError, mostrarPassword, password, ROLES (+2 more)

### Community 35 - "modificar_pedido"
Cohesion: 0.15
Nodes (6): obtener_pedido_por_id(), obtener_solicitudes_por_pedido(), pedido_tiene_historial(), delete_pedido(), _validar_fechas_disponibles(), soft_delete_pedido()

### Community 36 - "update"
Cohesion: 0.05
Nodes (37): Botón fantasma (contorno sobre oscuro), Botón principal relleno (Menta), Botón principal sobre fondo claro (Verde Ludovica), Cifra destacada (resumen), Componentes, Continuidad con la administración, Contrastes verificados (WCAG 2.1), Elevación (+29 more)

### Community 37 - "controllers/sectores.py"
Cohesion: 0.07
Nodes (23): listar_jefes_servicio(), tiene_jefes_activos(), evaluar_retiro(), retirar_sector(), confirm_delete(), create(), delete(), edit() (+15 more)

### Community 38 - "edit"
Cohesion: 0.17
Nodes (6): _configuracion_a_form(), edit(), _form_data(), _render_form(), update(), Template Jinja: configuracion/form.html

### Community 39 - "test_api_seguridad.py"
Cohesion: 0.17
Nodes (5): test_alimentacion_crea_residente_y_comedor_no_modifica(), test_api_sectores_es_json_y_conserva_inactivos(), test_jefe_crea_en_su_sector_y_no_crea_residentes(), test_logout_revoca_token_en_base(), test_personal_del_jefe_se_limita_en_backend()

### Community 40 - "MantenimientoView.vue"
Cohesion: 0.29
Nodes (6): Configuracion, obtenerConfiguracion(), useConfigStore, config, route, router

### Community 41 - "Input.vue"
Cohesion: 0.40
Nodes (3): emits, modelValue, props

### Community 42 - "ref_vueuse_core"
Cohesion: 0.15
Nodes (9): delegatedProps, forwardedProps, props, delegatedProps, forwardedProps, props, delegatedProps, forwardedProps (+1 more)

### Community 43 - "_error_conexion_bd"
Cohesion: 0.25
Nodes (4): reset_db(), reset_db(), seed_db(), _error_conexion_bd()

### Community 44 - "modificar_pedido"
Cohesion: 0.16
Nodes (10): props, props, props, props, delegatedProps, props, props, props (+2 more)

### Community 45 - "obtener_sector_activo_de_jefe"
Cohesion: 0.29
Nodes (4): obtener_pedido_detalle(), obtener_sector_activo_de_jefe(), obtener_detalle_pedido(), _obtener_sector()

### Community 46 - "db"
Cohesion: 0.15
Nodes (12): environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+4 more)

### Community 47 - "Sector"
Cohesion: 0.12
Nodes (8): Sector, TipoPersonal, get_tipo_personal_by_id(), get_jefes_en_otro_sector(), listar_sectores(), datos_api(), datos_baja(), test_retiro_tipo_menu_sin_y_con_asociaciones()

### Community 49 - "pedidos/validators.py"
Cohesion: 0.10
Nodes (20): aliases, components, composables, lib, ui, utils, font, iconLibrary (+12 more)

### Community 50 - "test_sectores_activo.py"
Cohesion: 0.09
Nodes (23): generarAlmuerzosResidentes(), listarPersonal(), listarTiposPersonal(), validarPeriodo(), cargando, cargarResidentes(), confirmar(), desde (+15 more)

### Community 51 - "autorizacionService.ts"
Cohesion: 0.23
Nodes (8): cargarCatalogos(), listarSectores(), listarTiposComida(), listarTiposMenu(), listarTodosLosSectores(), Parametros, cargarCatalogos(), cargarCatalogos()

### Community 52 - "test_tipos_menu.py"
Cohesion: 0.09
Nodes (10): validar_tipo_menu(), test_crear_tipo_menu_duplicado_inactivo_informa_estado(), test_crear_y_modificar_tipo_menu(), test_retiro_con_personal_asociado_desactiva(), test_retiro_sin_asociaciones_elimina_fila(), test_validar_tipo_menu_datos_validos(), test_validar_tipo_menu_estado_invalido(), test_validar_tipo_menu_inactivo() (+2 more)

### Community 53 - "MantenimientoView.vue"
Cohesion: 0.32
Nodes (5): tema, alternar(), leerPreferencia(), PreferenciaTema, useTemaStore

### Community 54 - "**Etapa 2**"
Cohesion: 0.20
Nodes (10): **Descripción**, **Descripción**, **Diseño responsive y accesibilidad**, **Etapa 2**, **Manejo de errores y validaciones**, **Modo mantenimiento y configuración**, **Notas**, **Requerimientos funcionales** (+2 more)

### Community 55 - "main.ts"
Cohesion: 0.17
Nodes (9): ETIQUETAS, store, app, auth, config, mensajes, Mensaje, TipoMensaje (+1 more)

### Community 56 - "resumenes.py"
Cohesion: 0.10
Nodes (9): agrupar_totales(), _celda(), generar_csv(), obtener_totales(), validar_filtros_exportacion(), validar_fecha_comidas_persona(), validar_filtros_comidas_autorizadas(), index_comidas_autorizadas() (+1 more)

### Community 57 - "SelectContent.vue"
Cohesion: 0.29
Nodes (4): delegatedProps, emits, forwarded, props

### Community 58 - "users/validators.py"
Cohesion: 0.25
Nodes (4): _rutas_api(), test_api_siempre_responde_json_y_no_expone_formularios(), test_cookie_administrativa_no_autentica_la_api(), test_toda_la_api_exige_bearer_antes_de_procesar_datos()

### Community 61 - "SoftDeleteMixin"
Cohesion: 0.07
Nodes (15): SoftDeleteMixin, Autorizacion, Cupo, Entrega, Estado, Pedido, Solicitud, _persistir_programacion() (+7 more)

### Community 62 - "layout.js"
Cohesion: 0.31
Nodes (4): guardarPreferencia(), isSidebarHidden(), setSidebarHidden(), syncDesktopToggle()

### Community 63 - "configuracion/services.py"
Cohesion: 0.04
Nodes (27): consultar_comidas_autorizadas(), listar_comidas_autorizadas(), obtener_comidas_autorizadas_persona(), _serializar_comida(), _serializar_persona(), _serializar_totales(), actualizar_configuracion(), _configuracion_por_defecto() (+19 more)

### Community 64 - "TipoMenu"
Cohesion: 0.11
Nodes (12): TipoMenu, contar_personal_asociado(), contar_solicitudes_asociadas(), get_tipo_menu_by_id(), get_tipo_menu_by_nombre(), listar_tipos_menu(), tiene_asociaciones(), crear_tipo_menu() (+4 more)

### Community 65 - "periodos.ts"
Cohesion: 0.26
Nodes (13): anterior, rango, siguiente, aFecha(), aIso(), diasDelCalendario(), lunesDe(), periodoVecino() (+5 more)

### Community 66 - "router/index.ts"
Cohesion: 0.20
Nodes (10): ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION, ROLES_OPERATIVOS, RUTA_INICIAL, auth, OPCIONES, router (+2 more)

### Community 67 - "personal/queries.py"
Cohesion: 0.18
Nodes (7): Personal, find_personal_by_id(), get_personal_by_dni(), get_personal_by_dni_excluyendo_id(), get_tipo_menu_by_id(), listar_personal(), modificar_personal()

### Community 68 - "PedidosView.vue"
Cohesion: 0.05
Nodes (44): buscarPersonal(), crearPersonal(), eliminarPersonal(), listarTiposMenu(), listarTiposPersonal(), modificarPersonal(), Parametros, abrirAlta() (+36 more)

### Community 69 - "entregas/services.py"
Cohesion: 0.07
Nodes (23): _validar_fecha(), validar_filtros_autorizacion(), _validar_id(), bloquear_solicitudes_autorizadas(), _condiciones_comidas_autorizadas(), _agrupar_personas(), _datos_persona(), listar_entregas() (+15 more)

### Community 70 - "obtener_sector_utilizable"
Cohesion: 0.33
Nodes (3): get_sector_by_id(), obtener_sector(), obtener_sector_utilizable()

### Community 71 - "_obtener_comidas_y_cupos"
Cohesion: 0.22
Nodes (3): validar_generacion(), test_rango_y_exclusiones_validos(), test_rechaza_entradas_invalidas()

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
Cohesion: 0.10
Nodes (12): listar_roles(), create(), delete(), edit(), _form_data(), index(), new(), _render_form() (+4 more)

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
Cohesion: 0.17
Nodes (8): _validar_comidas(), validar_datos_pedido(), _validar_excluidos(), _validar_fecha_iso(), validar_filtros_pedidos(), _validar_id_persona(), _validar_personas(), validar_reemplazo_pedido()

### Community 87 - "CalendarGrid.vue"
Cohesion: 0.50
Nodes (3): delegatedProps, forwardedProps, props

### Community 89 - "formatearFecha"
Cohesion: 0.33
Nodes (6): conDatos, diaDeshabilitado(), etiquetaDia(), tieneDatos(), tituloPeriodo, formatearFecha()

### Community 90 - "**Login y manejo de sesión**"
Cohesion: 0.40
Nodes (5): **Descripción**, **Login y manejo de sesión**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 95 - "crear_pedido"
Cohesion: 0.20
Nodes (5): obtener_estado_confirmado(), obtener_pedido_sector_fecha(), crear_pedido(), generar_fechas(), _respuesta_error()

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
Nodes (10): ImportacionCsvError, importar_personal_csv(), import_file(), _archivo_csv(), _crear_catalogos(), test_importacion_completa_exitosa(), test_importacion_descarta_sector_de_residente(), test_importacion_parcial_reporta_cada_rechazo() (+2 more)

### Community 101 - "entregas/queries.py"
Cohesion: 0.25
Nodes (3): consultar_resumen_entregas(), listar_entregas(), obtener_entrega()

### Community 104 - "CalendarHeader.vue"
Cohesion: 0.50
Nodes (3): delegatedProps, forwardedProps, props

### Community 108 - "users/services.py"
Cohesion: 0.11
Nodes (12): find_rol_by_nombre(), find_sector_id_by_user_id(), find_user_by_dni(), find_user_by_email_excluding(), find_user_by_id(), listar_usuarios(), tiene_pedidos_confirmados(), crear_usuario() (+4 more)

### Community 109 - "pedidos/services.py"
Cohesion: 0.14
Nodes (10): obtener_personal_por_ids(), obtener_solicitudes_del_periodo(), solicitudes_residentes_en_otros_sectores(), modificar_pedido(), _obtener_personal_valido(), _obtener_regulares_y_validar_duplicados(), _personas_por_comida(), _rechazar() (+2 more)

### Community 110 - "button/index.ts"
Cohesion: 0.14
Nodes (13): Props, props, buttonVariants, ButtonVariants, delegatedProps, forwardedProps, props, delegatedProps (+5 more)

### Community 126 - "personal/services.py"
Cohesion: 0.13
Nodes (8): _agregar_rechazo(), _catalogos_para_importacion(), _normalizar_nombre_csv(), obtener_listado_personal(), obtener_personal_sector(), obtener_personal_visible(), _resolver_fila_csv(), serializar_personal()

### Community 127 - "API REST para interfaces operativas de Vue.js con Autenticación Bearer"
Cohesion: 0.50
Nodes (4): API REST para interfaces operativas de Vue.js con Autenticación Bearer, Gestión de Cupos: Clasificación Automática Regular / Excepción, Especificación Trabajo Integrador 2026: Sistema Servicio de Alimentación, Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor

### Community 129 - "test_tipos_menu_controller.py"
Cohesion: 0.14
Nodes (7): client(), _login(), test_acceso_no_autenticado_redirige_a_login(), test_alta_tipo_menu_flujo(), test_edicion_tipo_menu_flujo(), test_listado_tipos_menu_y_filtros(), test_roles_no_administradores_responden_403()

### Community 131 - "personal_admin.py"
Cohesion: 0.08
Nodes (18): listar_tipos_personal(), listar_sectores_activos(), logout(), create(), delete(), edit(), _form_data(), import_page() (+10 more)

### Community 132 - "ListadoAutorizaciones.vue"
Cohesion: 0.06
Nodes (30): Cantidades, catalogosCargando, catalogosError, comidas, dias, ESTADOS, fecha, fechaCalendario (+22 more)

### Community 134 - "autenticar_peticion_api"
Cohesion: 0.25
Nodes (6): autenticar_peticion_api(), decorate(), token_required(), wrapped(), register_hooks(), check_web_authentication()

### Community 140 - "seed_database"
Cohesion: 0.24
Nodes (6): _get_or_create(), seed_database(), caso(), ensure(), persona(), test_seed_funciona_con_sector_activo()

### Community 141 - "http.ts"
Cohesion: 0.10
Nodes (7): ApiError, configurarHttp(), http, Manejadores, Parametros, Parametros, TipoResumen

### Community 144 - "**Autorización de pedidos**"
Cohesion: 0.33
Nodes (6): **Autorización de pedidos**, `GET /api/authorization-dates — fechas con pedidos registrados.`, `POST /api/authorizations/{request_id}/reject — motivo obligatorio y días anteriores.`, `POST /api/resident-lunches — generar los almuerzos de los residentes.`, `PUT /api/authorizations/{request_id} — cambios simultáneos sobre un pedido.`, `PUT /api/authorizations/{request_id} — corrección de autorizaciones y días anteriores.`

### Community 146 - "**Pedidos de comidas**"
Cohesion: 0.40
Nodes (5): **Pedidos de comidas**, `POST /api/requests — un pedido por sector y fecha.`, `POST /api/requests y PUT /api/requests/{request_id} — validación de residentes entre sectores.`, `POST, PUT y DELETE /api/requests — horario de corte y fechas pasadas.`, `POST y PUT /api/requests — criterio para determinar las excepciones.`

### Community 150 - "obtener_pedidos"
Cohesion: 0.22
Nodes (4): listar_pedidos_por_sector(), obtener_pedidos(), get_pedido(), get_pedidos()

### Community 154 - "users/validators.py"
Cohesion: 0.31
Nodes (4): _id_positivo(), _texto(), validar_alta_usuario(), validar_modificacion_usuario()

### Community 164 - "resident_lunches/queries.py"
Cohesion: 0.13
Nodes (6): catalogos(), pedidos_sector(), residentes_activos(), sector_residentes(), solicitudes_existentes(), generar()

## Knowledge Gaps
- **13 isolated node(s):** `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Diagrama/Recurso: favicon.webp` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1196 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `admin_required()` connect `personal_admin.py` to `importar_personal_csv`, `controllers/sectores.py`, `edit`, `controllers/auth.py`, `tipos_menu.py`, `admin_required`, `me`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `BaseModel` (e.g. with `seed_database()` and `app()`) actually correct?**
  _`BaseModel` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `database.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08288288288288288 - nodes in this community are weakly interconnected._
- **Why does `Sector` connect `Sector` to `database.py`, `personal/queries.py`, `personal_admin.py`, `controllers/sectores.py`, `obtener_sector_utilizable`, `importar_personal_csv`, `Rol`, `test_cupos_api.py`, `users/services.py`, `test_personal_import_web.py`, `test_sectores_jefes.py`, `SoftDeleteMixin`, `personal/services.py`, `configuracion/services.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `authorizations/validators.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09057971014492754 - nodes in this community are weakly interconnected._
- **Why does `roles_required()` connect `roles_required` to `authorizations/validators.py`, `modificar_pedido`, `entregas/services.py`, `controllers/auth.py`, `modificar_cupo`, `autenticar_peticion_api`, `obtener_pedidos`, `authorizations/services.py`, `resumenes.py`, `resumen_autorizaciones`, `_sesion`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._