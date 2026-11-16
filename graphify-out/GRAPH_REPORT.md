# Graph Report - code  (2026-11-16)

## Corpus Check
- 225 files · ~103,859 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 10, .css 2, .example 1)

## Summary
- 2304 nodes · 4564 edges · 138 communities (94 shown, 44 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 275 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `979db17b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- database.py
- validar_filtros_autorizacion
- listar_tipos_personal
- test_entregas_api.py
- test_pedidos_api.py
- Personal
- auth/services.py
- authorizations.py
- users/services.py
- test_cupos_api.py
- constants.py
- config.py
- comidas_autorizadas/services.py
- personal_admin.py
- test_users_controller.py
- test_resumenes_api.py
- edit
- error.py
- test_comidas_autorizadas_api.py
- test_sectores_jefes_web.py
- create_app
- test_sectores_jefes.py
- obtener_elementos_por_pagina
- autorizar_pedido
- test_seed_integral.py
- _sesion
- **Ampliaciones de la API**
- authorizations/services.py
- test_personal_baja.py
- test_personal_import_web.py
- test_configuracion.py
- users/services.py
- TheWelcome.vue
- _responder_resumen
- test_tipos_menu_controller.py
- modificar_pedido
- update
- controllers/sectores.py
- edit
- test_api_seguridad.py
- seed_database
- resumenes/services.py
- test_api_seguridad.py
- resumenes.py
- modificar_pedido
- test_seed_sql_pgadmin.py
- db
- sectores/validators.py
- seed_database
- pedidos/validators.py
- test_sectores_activo.py
- _reemplazar_solicitudes
- validar_tipo_menu
- listar_pedidos_autorizacion
- **Etapa 2**
- index
- crear_personal
- _rutas_api
- users/validators.py
- tipos_menu/validators.py
- web/__init__.py
- personal/services.py
- layout.js
- users/validators.py
- crear_pedido
- Template Jinja: templates/layout.html
- validar_filtros_api
- roles_required
- _obtener_personal_valido
- entregas/services.py
- test_tipos_comida_api.py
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
- **Autorización de pedidos**
- **Módulo de Carga de Pedidos**
- _obtener_estado_confirmado
- **Módulo de Autorización**
- **Reportes y Estadísticas**
- personal/__init__.py
- verificar_token_api
- delete
- **Login y manejo de sesión**
- **Pedidos de comidas**
- login_required
- serializar_configuracion
- client
- tsconfig.json
- **Arquitectura de la aplicación frontend**
- **Layout y navegación**
- _condiciones_pedidos_autorizacion
- .restore
- listar_entregas
- obtener_entrega
- test_crear_tipo_menu_duplicado_inactivo_informa_estado
- AGENTS.md: Reglas del Proyecto Ludovica y Rúbrica CRI-01..39
- test_crear_y_modificar_tipo_menu
- datetime
- get_jefes_en_otro_sector
- test_catalogos_devuelven_datos_completos
- Diagrama/Recurso: favicon.webp
- Diagrama/Recurso: hospital 2.jpg
- Diagrama/Recurso: hospital 3.jpg
- Diagrama/Recurso: hospital_fondo.jpg
- Diagrama/Recurso: hospital.jpg
- CLAUDE.md: Reglas de Trabajo y Entorno de Pruebas
- web
- Root README: Sistema de Gestión Hospital Sor María Ludovica
- env.d.ts
- test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt
- listar_entregas
- test_me_incluye_sector_del_jefe
- test_token_con_firma_ajena_es_rechazado
- test_paginacion_configurada_se_aplica_a_consultas_api
- test_mantenimiento_exige_token_antes_del_bloqueo
- autenticar_peticion_api
- test_api_sectores_es_json_y_conserva_inactivos
- test_jefe_no_puede_consultar_catalogo_de_sectores
- test_personal_del_jefe_se_limita_en_backend

## God Nodes (most connected - your core abstractions)
1. `roles_required()` - 53 edges
2. `BaseModel` - 47 edges
3. `Sector` - 46 edges
4. `TipoMenu` - 42 edges
5. `admin_required()` - 42 edges
6. `User` - 36 edges
7. `Personal` - 34 edges
8. `seed_database()` - 25 edges
9. `Pedido` - 24 edges
10. `TipoPersonal` - 24 edges

## Surprising Connections (you probably didn't know these)
- `get_configuracion()` --uses--> `Configuracion`  [INFERRED]
  admin/src/core/configuracion/queries.py → admin/src/core/models/configuracion.py
- `obtener_configuracion()` --uses--> `Configuracion`  [INFERRED]
  admin/src/core/configuracion/services.py → admin/src/core/models/configuracion.py
- `serializar_configuracion()` --uses--> `Configuracion`  [INFERRED]
  admin/src/core/configuracion/services.py → admin/src/core/models/configuracion.py
- `test_actualizar_configuracion_crea_fila_unica()` --uses--> `Configuracion`  [INFERRED]
  admin/tests/core/test_configuracion.py → admin/src/core/models/configuracion.py
- `test_obtener_configuracion_no_crea_fila_si_falta()` --uses--> `Configuracion`  [INFERRED]
  admin/tests/core/test_configuracion.py → admin/src/core/models/configuracion.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Interfaz Privada de Administración en Flask/Jinja** — admin_src_web_templates_layout_layout, admin_src_web_templates_users_index_index, admin_src_web_templates_sectores_index_index, admin_src_web_templates_personal_index_index [INFERRED 0.85]

## Communities (138 total, 44 thin omitted)

### Community 0 - "database.py"
Cohesion: 0.07
Nodes (10): BaseModel, CreationTimestampMixin, SoftDeleteMixin, TimestampMixin, Configuracion, Operacion, Permiso, ProgramacionPedido (+2 more)

### Community 1 - "validar_filtros_autorizacion"
Cohesion: 0.12
Nodes (10): _validar_fecha(), validar_filtros_autorizacion(), _validar_id(), validar_fecha_comidas_persona(), validar_filtros_comidas_autorizadas(), _es_id(), validar_entrega(), validar_filtros_entregas() (+2 more)

### Community 2 - "listar_tipos_personal"
Cohesion: 0.20
Nodes (3): listar_tipos_menu(), obtener_tipos_comida(), obtener_tipos_menu()

### Community 3 - "test_entregas_api.py"
Cohesion: 0.06
Nodes (29): _cantidad_entregas(), _cuerpo(), _entrega_de(), _post(), test_autentica_antes_de_validar(), test_cuerpo_invalido(), test_detalle_entrega_devuelve_la_estructura_del_registro(), test_detalle_entrega_inexistente_responde_404() (+21 more)

### Community 4 - "test_pedidos_api.py"
Cohesion: 0.05
Nodes (30): Cupo, _crear_pedido_con_compromisos(), _payload(), pedido_editable(), _preparar_pedido(), _solicitudes_activas(), test_cuenta_una_vez_autorizaciones_y_entregas_distintas(), test_delete_sigue_funcionando_con_bloqueo_de_pedido() (+22 more)

### Community 5 - "Personal"
Cohesion: 0.09
Nodes (13): Estado, Sector, listar_sectores(), test_seed_crea_cupo_por_sector_activo_y_comida_sin_duplicar(), test_put_controla_pedido_sector_y_estado(), preparar(), test_exclusiones_y_permisos(), test_generacion_con_pedido_simultaneo_postgresql() (+5 more)

### Community 6 - "auth/services.py"
Cohesion: 0.08
Nodes (18): AuthError, IncorrectPasswordError, _autenticar(), autenticar_admin(), autenticar_api(), _check_password(), generar_token_api(), validar_credenciales() (+10 more)

### Community 7 - "authorizations.py"
Cohesion: 0.13
Nodes (6): serializar_cupo(), validar_filtros_api(), create_quota(), index(), show_cupo(), update_quota()

### Community 8 - "users/services.py"
Cohesion: 0.07
Nodes (17): hash_password(), Rol, User, listar_jefes_servicio(), find_rol_by_nombre(), find_sector_id_by_user_id(), find_user_by_dni(), find_user_by_email_excluding() (+9 more)

### Community 9 - "test_cupos_api.py"
Cohesion: 0.07
Nodes (18): _crear_cupo(), datos_cupo(), test_alimentacion_crea_cupo(), test_alimentacion_modifica_cupo(), test_alimentacion_y_comedor_obtienen_detalle(), test_cupo_inexistente_responde_404(), test_datos_invalidos_responden_400(), test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno() (+10 more)

### Community 10 - "constants.py"
Cohesion: 0.08
Nodes (10): validar_filtros_personal(), validar_id_recurso(), validar_filtros_api(), index(), personnel(), show(), API REST para interfaces operativas de Vue.js con Autenticación Bearer, Gestión de Cupos: Clasificación Automática Regular / Excepción (+2 more)

### Community 11 - "config.py"
Cohesion: 0.11
Nodes (6): Config, DevelopmentConfig, ProductionConfig, TestingConfig, app_sql(), test_sql_respeta_asociacion_y_email_existentes()

### Community 12 - "comidas_autorizadas/services.py"
Cohesion: 0.17
Nodes (7): listar_comidas_autorizadas(), obtener_comidas_autorizadas_persona(), _serializar_comida(), _serializar_persona(), _serializar_totales(), index_comidas_autorizadas(), show_comidas_autorizadas()

### Community 13 - "personal_admin.py"
Cohesion: 0.13
Nodes (10): create(), delete(), edit(), _form_data(), import_file(), import_page(), new(), _personal_form() (+2 more)

### Community 14 - "test_users_controller.py"
Cohesion: 0.08
Nodes (16): _login_admin(), _login_jefe(), test_users_create_exitoso(), test_users_create_jefe_servicio_con_sector(), test_users_create_validaciones(), test_users_delete_administrador_rechazado(), test_users_edit_y_update(), test_users_index_filtros_y_orden() (+8 more)

### Community 15 - "test_resumenes_api.py"
Cohesion: 0.08
Nodes (15): test_agrupamiento_con_filtros_y_sin_resultados(), test_agrupamiento_invalido(), test_agrupamientos(), test_alcance_del_jefe(), test_autentica_antes_de_validar(), test_detalle_existente_separa_pedidas_y_autorizadas(), test_excluye_pedidos_eliminados(), test_filtros_invalidos() (+7 more)

### Community 16 - "edit"
Cohesion: 0.09
Nodes (14): obtener_tipo_menu(), retirar_tipo_menu(), confirm_delete(), create(), delete(), edit(), _form_data(), _get_tipo_menu_or_404() (+6 more)

### Community 17 - "error.py"
Cohesion: 0.13
Nodes (12): bad_request(), _build_response(), conflict(), forbidden(), http_exception(), HTTPError, internal_server_error(), method_not_allowed() (+4 more)

### Community 18 - "test_comidas_autorizadas_api.py"
Cohesion: 0.08
Nodes (17): _filas_csv(), _get(), test_alimentacion_tambien_consulta(), test_autentica_antes_de_validar(), test_csv_neutraliza_formulas_en_datos_de_personas(), test_exportacion_exige_rango_formato_y_rol(), test_exportaciones_csv_filtran_y_no_paginar(), test_filtros_combinables() (+9 more)

### Community 19 - "test_sectores_jefes_web.py"
Cohesion: 0.06
Nodes (25): get_configuracion(), _configuracion_por_defecto(), obtener_configuracion(), _guardar(), _sesion(), test_administrador_guarda_el_mensaje(), test_el_mensaje_guardado_se_muestra_en_el_formulario(), test_el_mensaje_se_guarda_sin_espacios_en_los_extremos() (+17 more)

### Community 20 - "create_app"
Cohesion: 0.09
Nodes (11): ensure_created(), init_app(), reset_db(), register_api_blueprints(), register_blueprints(), create_app(), reset_db(), seed_db() (+3 more)

### Community 21 - "test_sectores_jefes.py"
Cohesion: 0.09
Nodes (16): test_alta_sector_informa_error_en_activo(), test_sector_con_jefe_activo_no_se_desactiva_ni_retira(), test_sector_con_jefe_inactivo_se_desactiva_conservando_asociacion(), test_seed_funciona_con_sector_activo(), _asignar(), _crear_sector(), _crear_usuarios(), test_asigna_un_jefe_sin_sector_a_sector_activo() (+8 more)

### Community 22 - "obtener_elementos_por_pagina"
Cohesion: 0.04
Nodes (34): Autorizacion, Entrega, Pedido, Personal, Solicitud, TipoMenu, TipoPersonal, listar_pedidos_por_sector() (+26 more)

### Community 23 - "autorizar_pedido"
Cohesion: 0.10
Nodes (11): listar_solicitudes_activas(), obtener_datos_generales_pedido(), obtener_detalle_para_autorizacion(), obtener_estado_por_nombre(), obtener_pedido_activo(), obtener_ultima_autorizacion(), pedido_tiene_autorizaciones_positivas(), serializar_detalle_autorizacion() (+3 more)

### Community 24 - "test_seed_integral.py"
Cohesion: 0.13
Nodes (9): _login(), _pedido(), _persona(), test_csv_de_demostracion_informa_altas_y_rechazos(), test_seed_conserva_ediciones_bajas_y_configuracion(), test_seed_fechas_relativas_en_cambio_de_anio_y_mes(), test_seed_integridad_del_circuito_y_catalogos(), test_seed_permite_modificar_y_autorizar_por_http() (+1 more)

### Community 25 - "_sesion"
Cohesion: 0.09
Nodes (13): es_ruta_bloqueable(), _activar(), _guardar_desde_settings(), _sesion(), test_activar_bloquea_la_api_con_el_mensaje(), test_activar_sin_mensaje_muestra_error_y_no_bloquea(), test_desactivar_restablece_el_funcionamiento(), test_el_administrador_sigue_operando_en_mantenimiento() (+5 more)

### Community 26 - "**Ampliaciones de la API**"
Cohesion: 0.11
Nodes (19): **Ampliaciones de la API**, **Autenticación**, **Autorización de pedidos**, **Cupos por sector**, **Entregas**, **Exportaciones**, `GET /api/authorized-meals y GET /api/summaries/* — exportación a CSV.`, `GET /api/configuration — consultar parámetros generales necesarios para las interfaces.` (+11 more)

### Community 27 - "authorizations/services.py"
Cohesion: 0.06
Nodes (33): crearCupo(), listarCupos(), modificarCupo(), validarCupo(), cantidad, cantidadEditada, cargando, cargarCupos() (+25 more)

### Community 28 - "test_personal_baja.py"
Cohesion: 0.15
Nodes (8): _cliente_autenticado(), test_baja_con_historial_desactiva_sin_ocultar(), test_baja_sin_historial_es_logica(), test_baja_sin_sesion_responde_401_antes_de_buscar(), test_comedor_no_puede_dar_de_baja(), test_jefe_no_puede_retirar_personal_ajeno_ni_residentes(), test_jefe_sin_sector_no_puede_dar_de_baja(), test_persona_inexistente_responde_404()

### Community 29 - "test_personal_import_web.py"
Cohesion: 0.10
Nodes (13): _archivo_csv(), _crear_catalogos(), test_importacion_completa_exitosa(), test_importacion_descarta_sector_de_residente(), test_importacion_parcial_reporta_cada_rechazo(), _crear_catalogos(), _csv(), _sesion_admin() (+5 more)

### Community 30 - "test_configuracion.py"
Cohesion: 0.14
Nodes (7): _normalizar_modo_mantenimiento(), validar_configuracion(), test_actualizar_configuracion_crea_fila_unica(), test_obtener_configuracion_no_crea_fila_si_falta(), test_validar_configuracion_acepta_paginacion_en_rango(), test_validar_configuracion_rechaza_paginacion_fuera_de_rango(), test_validar_configuracion_requiere_mensaje_si_mantenimiento_activo()

### Community 31 - "users/services.py"
Cohesion: 0.05
Nodes (23): obtener_elementos_por_pagina(), listar_cupos(), max_cantidad_autorizada_o_entregada(), obtener_cupo(), obtener_cupo_por_id(), obtener_sector(), obtener_sector_activo_de_jefe(), obtener_tipo_comida() (+15 more)

### Community 32 - "TheWelcome.vue"
Cohesion: 0.17
Nodes (9): ETIQUETAS, store, app, auth, config, mensajes, Mensaje, TipoMensaje (+1 more)

### Community 33 - "_responder_resumen"
Cohesion: 0.13
Nodes (7): test_cabecera_invalida_responde_401(), test_claims_invalidos_no_producen_500(), test_id_fuera_de_rango_no_llega_a_base(), test_login_operativo_permite_usar_token_sin_cookie(), test_login_rechaza_cuerpos_invalidos_sin_excepciones(), test_personal_rechaza_filtros_invalidos(), test_token_no_habilita_usuario_retirado()

### Community 34 - "test_tipos_menu_controller.py"
Cohesion: 0.16
Nodes (7): _login(), test_acceso_no_autenticado_redirige_a_login(), test_alta_tipo_menu_flujo(), test_edicion_tipo_menu_flujo(), test_listado_tipos_menu_y_filtros(), test_retiro_tipo_menu_sin_y_con_asociaciones(), test_roles_no_administradores_responden_403()

### Community 35 - "modificar_pedido"
Cohesion: 0.05
Nodes (21): bloquear_cupos(), obtener_comidas_por_nombre(), obtener_estado_confirmado(), obtener_pedido_por_id(), obtener_personal_por_ids(), obtener_solicitudes_del_periodo(), pedido_tiene_historial(), crear_pedido() (+13 more)

### Community 36 - "update"
Cohesion: 0.05
Nodes (37): Botón fantasma (contorno sobre oscuro), Botón principal relleno (Menta), Botón principal sobre fondo claro (Verde Ludovica), Cifra destacada (resumen), Componentes, Continuidad con la administración, Contrastes verificados (WCAG 2.1), Elevación (+29 more)

### Community 37 - "controllers/sectores.py"
Cohesion: 0.13
Nodes (12): confirm_delete(), create(), delete(), edit(), _form_data(), _get_sector_or_404(), new(), _render_form() (+4 more)

### Community 38 - "edit"
Cohesion: 0.15
Nodes (6): _configuracion_a_form(), edit(), _form_data(), _render_form(), update(), Template Jinja: configuracion/form.html

### Community 39 - "test_api_seguridad.py"
Cohesion: 0.08
Nodes (11): test_admin_solo_inicia_sesion_por_html(), test_alimentacion_crea_residente_y_comedor_no_modifica(), test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt(), test_catalogos_devuelven_datos_completos(), test_error_http_no_previsto_tambien_es_json(), test_jefe_crea_en_su_sector_y_no_crea_residentes(), test_jefe_no_modifica_ajenos_residentes_ni_traslada(), test_me_incluye_sector_del_jefe() (+3 more)

### Community 40 - "seed_database"
Cohesion: 0.21
Nodes (5): app(), bearer_headers(), headers(), password_hash_api(), usuarios_api()

### Community 41 - "resumenes/services.py"
Cohesion: 0.10
Nodes (10): obtener_sector_activo_de_jefe(), delete_pedido(), obtener_detalle_pedido(), obtener_pedidos(), consultar_cantidades_comidas(), _comparar_cantidades(), obtener_resumen_comidas(), get_pedido() (+2 more)

### Community 42 - "test_api_seguridad.py"
Cohesion: 0.09
Nodes (21): emits, forwarded, props, delegatedProps, props, delegatedProps, forwardedProps, props (+13 more)

### Community 43 - "resumenes.py"
Cohesion: 0.11
Nodes (11): agrupar_totales(), _celda(), generar_csv(), obtener_totales(), validar_filtros_exportacion(), consultar_comidas_autorizadas(), validar_filtros_resumen(), _responder_resumen() (+3 more)

### Community 44 - "modificar_pedido"
Cohesion: 0.14
Nodes (11): props, props, props, props, props, delegatedProps, props, props (+3 more)

### Community 45 - "test_seed_sql_pgadmin.py"
Cohesion: 0.14
Nodes (9): _filas(), carga_sql(), cargar(), _ejecutar(), test_sql_conserva_seed_python_preexistente(), test_sql_error_revierte_toda_la_carga(), test_sql_fechas_relativas_en_limites_de_calendario(), test_sql_recorridos_integrales() (+1 more)

### Community 46 - "db"
Cohesion: 0.15
Nodes (12): environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+4 more)

### Community 47 - "sectores/validators.py"
Cohesion: 0.12
Nodes (8): crear_sector(), _hay_jefes_nuevos(), modificar_sector(), _entero_positivo(), validar_filtros_listado(), validar_ids_jefes(), validar_sector(), test_filtro_activo_distingue_sectores()

### Community 48 - "seed_database"
Cohesion: 0.18
Nodes (7): _get_or_create(), seed_database(), caso(), ensure(), persona(), test_seed_crea_desayuno_de_quirofano_hoy_autorizado_y_entregado(), test_seed_revierte_altas_si_falla_el_commit()

### Community 49 - "pedidos/validators.py"
Cohesion: 0.10
Nodes (20): aliases, components, composables, lib, ui, utils, font, iconLibrary (+12 more)

### Community 50 - "test_sectores_activo.py"
Cohesion: 0.09
Nodes (23): generarAlmuerzosResidentes(), listarPersonal(), listarTiposPersonal(), validarPeriodo(), cargando, cargarResidentes(), confirmar(), desde (+15 more)

### Community 52 - "validar_tipo_menu"
Cohesion: 0.12
Nodes (8): crear_tipo_menu(), modificar_tipo_menu(), validar_tipo_menu(), test_validar_tipo_menu_datos_validos(), test_validar_tipo_menu_estado_invalido(), test_validar_tipo_menu_inactivo(), test_validar_tipo_menu_nombre_demasiado_largo(), test_validar_tipo_menu_nombre_vacio()

### Community 53 - "listar_pedidos_autorizacion"
Cohesion: 0.18
Nodes (5): resumir_solicitudes_por_pedido(), listar_pedidos_autorizacion(), obtener_detalle_pedido_autorizacion(), get_authorization_detail(), list_authorizations()

### Community 54 - "**Etapa 2**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Diseño responsive y accesibilidad**, **Etapa 2**, **Manejo de errores y validaciones**, **Requerimientos funcionales**, **Requerimientos funcionales**

### Community 55 - "index"
Cohesion: 0.20
Nodes (5): listar_tipos_personal(), obtener_tipos_personal(), obtener_listado_personal(), obtener_personal_sector(), index()

### Community 56 - "crear_personal"
Cohesion: 0.24
Nodes (5): crear_personal(), crear_personal_operativo(), _como_texto(), _validar_id(), validar_personal()

### Community 57 - "_rutas_api"
Cohesion: 0.10
Nodes (7): ApiError, configurarHttp(), http, Manejadores, Parametros, Parametros, TipoResumen

### Community 58 - "users/validators.py"
Cohesion: 0.25
Nodes (4): _rutas_api(), test_api_siempre_responde_json_y_no_expone_formularios(), test_cookie_administrativa_no_autentica_la_api(), test_toda_la_api_exige_bearer_antes_de_procesar_datos()

### Community 59 - "tipos_menu/validators.py"
Cohesion: 0.25
Nodes (3): _entero_positivo(), validar_filtros_listado(), test_validar_filtros_listado()

### Community 61 - "personal/services.py"
Cohesion: 0.12
Nodes (10): _agregar_rechazo(), _catalogos_para_importacion(), ImportacionCsvError, importar_personal_csv(), _normalizar_nombre_csv(), obtener_personal_visible(), _resolver_fila_csv(), serializar_personal() (+2 more)

### Community 62 - "layout.js"
Cohesion: 0.31
Nodes (4): guardarPreferencia(), isSidebarHidden(), setSidebarHidden(), syncDesktopToggle()

### Community 63 - "users/validators.py"
Cohesion: 0.31
Nodes (4): _id_positivo(), _texto(), validar_alta_usuario(), validar_modificacion_usuario()

### Community 64 - "crear_pedido"
Cohesion: 0.22
Nodes (8): auth, router, login(), logout(), RespuestaLogin, guardarToken(), leerToken(), useAuthStore

### Community 65 - "Template Jinja: templates/layout.html"
Cohesion: 0.20
Nodes (10): Template Jinja: auth/login.html, Template Jinja: auth/me.html, Template Jinja: templates/error.html, Template Jinja: templates/home.html, Template Jinja: templates/layout.html, Template Jinja: personal/form.html, Template Jinja: personal/import.html, Template Jinja: personal/index.html (+2 more)

### Community 66 - "validar_filtros_api"
Cohesion: 0.16
Nodes (14): Rol, ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION, ROLES_OPERATIVOS, RUTA_INICIAL, auth, OPCIONES (+6 more)

### Community 67 - "roles_required"
Cohesion: 0.05
Nodes (17): serializar_usuario_api(), me(), reject_request(), update_authorization(), meal_types(), menu_types(), personnel_types(), roles_required() (+9 more)

### Community 69 - "entregas/services.py"
Cohesion: 0.08
Nodes (11): bloquear_solicitudes_autorizadas(), _condiciones_comidas_autorizadas(), obtener_detalle_entrega(), obtener_resumen_entregas(), registrar_entrega(), _serializar_entrega_registro(), _serializar_persona(), create_entrega() (+3 more)

### Community 71 - "_obtener_comidas_y_cupos"
Cohesion: 0.12
Nodes (9): validar_datos_pedido(), _validar_fecha_iso(), validar_filtros_pedidos(), _validar_id_persona(), _validar_personas(), validar_reemplazo_pedido(), validar_generacion(), test_rango_y_exclusiones_validos() (+1 more)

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
Cohesion: 0.09
Nodes (17): find_user_by_id(), listar_roles(), listar_sectores_activos(), tiene_pedidos_confirmados(), soft_delete_user(), toggle_block_user(), index(), create() (+9 more)

### Community 79 - "_get_tipo_menu_or_404"
Cohesion: 0.07
Nodes (24): exportarAutorizaciones(), listarSectores(), listarTiposComida(), listarTiposMenu(), Parametros, cargando, cargarCatalogos(), catalogosError (+16 more)

### Community 80 - "**Requisitos técnicos y pautas de trabajo**"
Cohesion: 0.50
Nodes (3): 1 Requisitos técnicos, Aclaraciones del 2/11, **Requisitos técnicos y pautas de trabajo**

### Community 82 - "**Módulo de Carga de Pedidos**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Módulo de Carga de Pedidos**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 83 - "_obtener_estado_confirmado"
Cohesion: 0.29
Nodes (4): delegatedProps, emits, forwarded, props

### Community 84 - "**Módulo de Autorización**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Módulo de Autorización**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 85 - "**Reportes y Estadísticas**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Notas**, **Permisos**, **Reportes y Estadísticas**, **Requerimientos funcionales**

### Community 86 - "personal/__init__.py"
Cohesion: 0.19
Nodes (5): find_personal_by_id(), get_personal_by_dni_excluyendo_id(), modificar_personal(), soft_delete_personal(), test_error_de_integridad_revierte_la_baja()

### Community 87 - "verificar_token_api"
Cohesion: 0.16
Nodes (6): token_esta_revocado(), revocar_token_api(), verificar_token_api(), TokenRevocado, logout(), test_logout_revoca_token_en_base()

### Community 89 - "delete"
Cohesion: 0.29
Nodes (6): Configuracion, obtenerConfiguracion(), useConfigStore, config, route, router

### Community 90 - "**Login y manejo de sesión**"
Cohesion: 0.40
Nodes (5): **Descripción**, **Login y manejo de sesión**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 91 - "**Pedidos de comidas**"
Cohesion: 0.33
Nodes (3): actualizar_configuracion(), test_mantenimiento_exige_token_antes_del_bloqueo(), test_paginacion_configurada_se_aplica_a_consultas_api()

### Community 97 - "tsconfig.json"
Cohesion: 0.40
Nodes (4): compilerOptions, paths, files, references

### Community 98 - "**Arquitectura de la aplicación frontend**"
Cohesion: 0.50
Nodes (4): **Arquitectura de la aplicación frontend**, **Descripción**, **Notas**, **Requerimientos funcionales**

### Community 99 - "**Layout y navegación**"
Cohesion: 0.50
Nodes (4): **Descripción**, **Layout y navegación**, **Notas**, **Requerimientos funcionales**

### Community 100 - "_condiciones_pedidos_autorizacion"
Cohesion: 0.33
Nodes (3): _condiciones_pedidos_autorizacion(), listar_fechas_con_pedidos(), listar_pedidos_para_autorizacion()

### Community 101 - ".restore"
Cohesion: 0.33
Nodes (3): tiene_jefes_activos(), evaluar_retiro(), retirar_sector()

### Community 108 - "datetime"
Cohesion: 0.06
Nodes (12): serializar_listado_autorizaciones(), listar_tipos_comida(), consultar_resumen_entregas(), listar_entregas(), obtener_entrega(), TipoComida, catalogos(), pedidos_sector() (+4 more)

### Community 109 - "get_jefes_en_otro_sector"
Cohesion: 0.33
Nodes (3): get_jefes_en_otro_sector(), get_users_by_ids(), _validar_jefes()

### Community 125 - "test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt"
Cohesion: 0.40
Nodes (3): emits, modelValue, props

### Community 127 - "test_me_incluye_sector_del_jefe"
Cohesion: 0.50
Nodes (4): **Descripción**, **Modo mantenimiento y configuración**, **Notas**, **Requerimientos funcionales**

### Community 134 - "autenticar_peticion_api"
Cohesion: 0.22
Nodes (6): autenticar_peticion_api(), decorate(), token_required(), wrapped(), register_hooks(), check_web_authentication()

## Knowledge Gaps
- **13 isolated node(s):** `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Diagrama/Recurso: favicon.webp` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1220 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **44 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `roles_required()` connect `roles_required` to `entregas/services.py`, `auth/services.py`, `authorizations.py`, `autenticar_peticion_api`, `resumenes/services.py`, `constants.py`, `resumenes.py`, `comidas_autorizadas/services.py`, `listar_pedidos_autorizacion`, `verificar_token_api`, `serializar_configuracion`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `BaseModel` (e.g. with `seed_database()` and `app()`) actually correct?**
  _`BaseModel` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `database.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07305061559507524 - nodes in this community are weakly interconnected._
- **Why does `TipoMenu` connect `obtener_elementos_por_pagina` to `database.py`, `listar_tipos_personal`, `test_tipos_menu_controller.py`, `test_pedidos_api.py`, `Personal`, `datetime`, `edit`, `test_personal_import_web.py`, `validar_tipo_menu`, `personal/services.py`, `users/services.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Are the 33 inferred relationships involving `Sector` (e.g. with `listar_personal()` and `_catalogos_para_importacion()`) actually correct?**
  _`Sector` has 33 INFERRED edges - model-reasoned connections that need verification._
- **Should `validar_filtros_autorizacion` be split into smaller, more focused modules?**
  _Cohesion score 0.11692307692307692 - nodes in this community are weakly interconnected._