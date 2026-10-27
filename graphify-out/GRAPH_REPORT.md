# Graph Report - code  (2026-10-27)

## Corpus Check
- 141 files · ~75,164 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 4, .css 1)

## Summary
- 1739 nodes · 3677 edges · 95 communities (67 shown, 28 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 249 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1abdd34d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- database.py
- validar_filtros_autorizacion
- Sector
- test_entregas_api.py
- test_pedidos_api.py
- test_comidas_autorizadas_api.py
- controllers/auth.py
- listar_pedidos_autorizacion
- users/services.py
- test_cupos_api.py
- roles_required
- web/__init__.py
- comidas_autorizadas/services.py
- Template Jinja: templates/layout.html
- test_users_controller.py
- test_resumenes_api.py
- edit
- error.py
- test_comidas_autorizadas_api.py
- test_sectores_jefes_web.py
- web/__init__.py
- test_sectores_jefes.py
- configuracion/services.py
- authorizations/services.py
- _persona
- _sesion
- pedidos/services.py
- serializar_usuario_api
- _cliente_autenticado
- test_personal_import_web.py
- test_configuracion.py
- modificar_cupo
- controllers/configuracion.py
- _responder_resumen
- test_tipos_menu_controller.py
- personal/services.py
- tipos_menu.py
- controllers/sectores.py
- cupos/validators.py
- _pedido
- seed_database
- test_api_seguridad.py
- auth/services.py
- configuracion/__init__.py
- modificar_pedido
- test_seed_sql_pgadmin.py
- db
- catalogos/services.py
- roles_required
- pedidos/validators.py
- test_sectores_activo.py
- tipo_personal.py
- validar_tipo_menu
- pytest
- evaluar_retiro
- User
- resumenes/services.py
- sectores/validators.py
- users/validators.py
- tipos_menu/validators.py
- autenticar_peticion_api
- personal_admin.py
- layout.js
- me
- crear_pedido
- controllers/__init__.py
- TipoMenu
- obtener_solicitudes_del_periodo
- test_sql_recorridos_integrales
- entregas.py
- _obtener_comidas_y_cupos
- config.py
- test_configuracion_api.py
- test_configuracion_controller.py
- _ErrorPedido
- decorators.py
- generar_fechas
- _rechazar
- AGENTS.md: Reglas del Proyecto Ludovica y Rúbrica CRI-01..39
- Diagrama/Recurso: favicon.webp
- Diagrama/Recurso: hospital 2.jpg
- Diagrama/Recurso: hospital 3.jpg
- Diagrama/Recurso: hospital_fondo.jpg
- Diagrama/Recurso: hospital.jpg
- CLAUDE.md: Reglas de Trabajo y Entorno de Pruebas
- web
- Root README: Sistema de Gestión Hospital Sor María Ludovica

## God Nodes (most connected - your core abstractions)
1. `roles_required()` - 50 edges
2. `BaseModel` - 47 edges
3. `Sector` - 47 edges
4. `admin_required()` - 42 edges
5. `TipoMenu` - 41 edges
6. `User` - 38 edges
7. `Personal` - 36 edges
8. `Pedido` - 28 edges
9. `seed_database()` - 26 edges
10. `Solicitud` - 23 edges

## Surprising Connections (you probably didn't know these)
- `pedido()` --calls--> `Pedido`  [INFERRED]
  admin/tests/web/test_entregas_api.py → admin/src/core/models/pedido.py
- `headers()` --calls--> `generar_token_api()`  [INFERRED]
  admin/tests/conftest.py → admin/src/core/auth/services.py
- `seed_database()` --uses--> `BaseModel`  [INFERRED]
  admin/src/core/seed.py → admin/src/core/database.py
- `app()` --uses--> `BaseModel`  [INFERRED]
  admin/tests/conftest.py → admin/src/core/database.py
- `_filas()` --uses--> `BaseModel`  [INFERRED]
  admin/tests/core/test_seed_integral.py → admin/src/core/database.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Interfaz Privada de Administración en Flask/Jinja** — admin_src_web_templates_layout_layout, admin_src_web_templates_users_index_index, admin_src_web_templates_sectores_index_index, admin_src_web_templates_personal_index_index [INFERRED 0.85]

## Communities (95 total, 28 thin omitted)

### Community 0 - "database.py"
Cohesion: 0.08
Nodes (9): BaseModel, CreationTimestampMixin, Configuracion, Cupo, Operacion, Permiso, ProgramacionPedido, TipoOperacion (+1 more)

### Community 1 - "validar_filtros_autorizacion"
Cohesion: 0.10
Nodes (11): _validar_fecha(), validar_filtros_autorizacion(), _validar_id(), validar_fecha_comidas_persona(), validar_filtros_comidas_autorizadas(), validar_filtros_entregas(), validar_filtros_resumen_entregas(), validar_filtros_resumen() (+3 more)

### Community 2 - "Sector"
Cohesion: 0.08
Nodes (14): SoftDeleteMixin, TimestampMixin, Personal, Sector, TipoPersonal, get_personal_by_dni(), get_tipo_menu_by_id(), get_tipo_personal_by_id() (+6 more)

### Community 3 - "test_entregas_api.py"
Cohesion: 0.06
Nodes (29): _cantidad_entregas(), _cuerpo(), _entrega_de(), _post(), test_autentica_antes_de_validar(), test_cuerpo_invalido(), test_detalle_entrega_devuelve_la_estructura_del_registro(), test_detalle_entrega_inexistente_responde_404() (+21 more)

### Community 4 - "test_pedidos_api.py"
Cohesion: 0.05
Nodes (26): _crear_pedido_con_compromisos(), _payload(), pedido_editable(), _solicitudes_activas(), test_cuenta_una_vez_autorizaciones_y_entregas_distintas(), test_delete_sigue_funcionando_con_bloqueo_de_pedido(), test_endpoint_aplica_la_misma_lista_a_cada_comida(), test_endpoint_guarda_estado_regular_y_excepcion_segun_el_cupo() (+18 more)

### Community 5 - "test_comidas_autorizadas_api.py"
Cohesion: 0.07
Nodes (13): bloquear_solicitudes_autorizadas(), _condiciones_comidas_autorizadas(), Entrega, Estado, TipoComida, tiene_historial_personal(), test_seed_crea_cupo_por_sector_activo_y_comida_sin_duplicar(), datos_comidas() (+5 more)

### Community 6 - "controllers/auth.py"
Cohesion: 0.08
Nodes (16): AuthError, IncorrectPasswordError, _autenticar(), autenticar_admin(), autenticar_api(), validar_credenciales(), AdminCannotUseApiError, EmailAlreadyExistsError (+8 more)

### Community 7 - "listar_pedidos_autorizacion"
Cohesion: 0.18
Nodes (5): resumir_solicitudes_por_pedido(), listar_pedidos_autorizacion(), obtener_detalle_pedido_autorizacion(), get_authorization_detail(), list_authorizations()

### Community 8 - "users/services.py"
Cohesion: 0.06
Nodes (24): obtener_personal_visible(), obtener_sector_utilizable(), find_rol_by_nombre(), find_sector_id_by_user_id(), find_user_by_dni(), find_user_by_email(), find_user_by_email_excluding(), listar_roles() (+16 more)

### Community 9 - "test_cupos_api.py"
Cohesion: 0.07
Nodes (18): _crear_cupo(), datos_cupo(), test_alimentacion_crea_cupo(), test_alimentacion_modifica_cupo(), test_alimentacion_y_comedor_obtienen_detalle(), test_cupo_inexistente_responde_404(), test_datos_invalidos_responden_400(), test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno() (+10 more)

### Community 10 - "roles_required"
Cohesion: 0.09
Nodes (10): _como_texto(), validar_filtros_personal(), _validar_id(), validar_id_recurso(), validar_personal(), personnel(), API REST para interfaces operativas de Vue.js con Autenticación Bearer, Gestión de Cupos: Clasificación Automática Regular / Excepción (+2 more)

### Community 12 - "comidas_autorizadas/services.py"
Cohesion: 0.23
Nodes (6): consultar_comidas_autorizadas(), listar_comidas_autorizadas(), obtener_comidas_autorizadas_persona(), _serializar_comida(), _serializar_persona(), _serializar_totales()

### Community 13 - "Template Jinja: templates/layout.html"
Cohesion: 0.18
Nodes (11): Template Jinja: auth/login.html, Template Jinja: auth/me.html, Template Jinja: templates/error.html, Template Jinja: templates/home.html, Template Jinja: templates/layout.html, Template Jinja: personal/form.html, Template Jinja: personal/import.html, Template Jinja: personal/index.html (+3 more)

### Community 14 - "test_users_controller.py"
Cohesion: 0.08
Nodes (16): _login_admin(), _login_jefe(), test_users_create_exitoso(), test_users_create_jefe_servicio_con_sector(), test_users_create_validaciones(), test_users_delete_administrador_rechazado(), test_users_edit_y_update(), test_users_index_filtros_y_orden() (+8 more)

### Community 15 - "test_resumenes_api.py"
Cohesion: 0.08
Nodes (15): test_agrupamiento_con_filtros_y_sin_resultados(), test_agrupamiento_invalido(), test_agrupamientos(), test_alcance_del_jefe(), test_autentica_antes_de_validar(), test_detalle_existente_separa_pedidas_y_autorizadas(), test_excluye_pedidos_eliminados(), test_filtros_invalidos() (+7 more)

### Community 16 - "edit"
Cohesion: 0.25
Nodes (4): edit(), index(), new(), _render_form()

### Community 17 - "error.py"
Cohesion: 0.13
Nodes (12): bad_request(), _build_response(), conflict(), forbidden(), http_exception(), HTTPError, internal_server_error(), method_not_allowed() (+4 more)

### Community 18 - "test_comidas_autorizadas_api.py"
Cohesion: 0.09
Nodes (12): _get(), test_alimentacion_tambien_consulta(), test_autentica_antes_de_validar(), test_filtros_combinables(), test_filtros_invalidos_o_ausentes(), test_listado_por_fecha_solo_autorizadas_y_totales(), test_persona_con_decision_revertida_no_tiene_comidas(), test_persona_en_fecha() (+4 more)

### Community 19 - "test_sectores_jefes_web.py"
Cohesion: 0.06
Nodes (25): get_configuracion(), _configuracion_por_defecto(), obtener_configuracion(), _guardar(), _sesion(), test_administrador_guarda_el_mensaje(), test_el_mensaje_guardado_se_muestra_en_el_formulario(), test_el_mensaje_se_guarda_sin_espacios_en_los_extremos() (+17 more)

### Community 20 - "web/__init__.py"
Cohesion: 0.12
Nodes (8): ensure_created(), init_app(), reset_db(), register_api_blueprints(), create_app(), reset_db(), seed_db(), _error_conexion_bd()

### Community 21 - "test_sectores_jefes.py"
Cohesion: 0.16
Nodes (12): _asignar(), _crear_sector(), _crear_usuarios(), test_asigna_un_jefe_sin_sector_a_sector_activo(), test_asigna_varios_jefes_al_mismo_sector(), test_reactivar_y_asignar_en_el_mismo_envio(), test_rechaza_jefe_activo_en_sector_inactivo(), test_rechaza_jefe_asociado_a_otro_sector() (+4 more)

### Community 22 - "configuracion/services.py"
Cohesion: 0.10
Nodes (8): obtener_elementos_por_pagina(), listar_cupos(), obtener_listado_cupos(), listar_sectores(), obtener_listado_sectores(), obtener_sector(), serializar_sector(), obtener_listado_tipos_menu()

### Community 23 - "authorizations/services.py"
Cohesion: 0.08
Nodes (16): _condiciones_pedidos_autorizacion(), listar_fechas_con_pedidos(), listar_pedidos_para_autorizacion(), listar_solicitudes_activas(), obtener_datos_generales_pedido(), obtener_detalle_para_autorizacion(), obtener_estado_por_nombre(), obtener_pedido_activo() (+8 more)

### Community 24 - "_persona"
Cohesion: 0.18
Nodes (6): _login(), _persona(), test_csv_de_demostracion_informa_altas_y_rechazos(), test_seed_integridad_del_circuito_y_catalogos(), test_seed_permite_modificar_y_autorizar_por_http(), test_seed_recorrido_de_roles_resumenes_y_entregas()

### Community 25 - "_sesion"
Cohesion: 0.10
Nodes (13): _activar(), client(), _guardar_desde_settings(), _sesion(), test_activar_bloquea_la_api_con_el_mensaje(), test_activar_sin_mensaje_muestra_error_y_no_bloquea(), test_desactivar_restablece_el_funcionamiento(), test_el_administrador_sigue_operando_en_mantenimiento() (+5 more)

### Community 26 - "pedidos/services.py"
Cohesion: 0.09
Nodes (10): listar_entregas(), obtener_entrega(), Pedido, Solicitud, listar_pedidos_por_sector(), obtener_pedido_detalle(), obtener_solicitudes_por_pedido(), _persistir_programacion() (+2 more)

### Community 27 - "serializar_usuario_api"
Cohesion: 0.11
Nodes (7): serializar_usuario_api(), me(), create_personal_route(), index_personal(), show_personal(), soft_delete_personal_route(), update_personal_route()

### Community 28 - "_cliente_autenticado"
Cohesion: 0.14
Nodes (9): _cliente_autenticado(), _crear_historial(), test_baja_con_historial_desactiva_sin_ocultar(), test_baja_sin_historial_es_logica(), test_baja_sin_sesion_responde_401_antes_de_buscar(), test_comedor_no_puede_dar_de_baja(), test_jefe_no_puede_retirar_personal_ajeno_ni_residentes(), test_jefe_sin_sector_no_puede_dar_de_baja() (+1 more)

### Community 29 - "test_personal_import_web.py"
Cohesion: 0.17
Nodes (8): _crear_catalogos(), _csv(), _sesion_admin(), test_api_importacion_requiere_administrador(), test_importacion_administrativa_no_se_expone_en_api(), test_pantalla_html_identifica_personas_no_importadas(), test_pantalla_html_muestra_informe(), test_pantalla_html_muestra_listado_y_alta()

### Community 30 - "test_configuracion.py"
Cohesion: 0.10
Nodes (10): actualizar_configuracion(), _normalizar_modo_mantenimiento(), validar_configuracion(), test_actualizar_configuracion_crea_fila_unica(), test_obtener_configuracion_no_crea_fila_si_falta(), test_validar_configuracion_acepta_paginacion_en_rango(), test_validar_configuracion_rechaza_paginacion_fuera_de_rango(), test_validar_configuracion_requiere_mensaje_si_mantenimiento_activo() (+2 more)

### Community 31 - "modificar_cupo"
Cohesion: 0.12
Nodes (9): max_cantidad_autorizada_o_entregada(), obtener_cupo(), obtener_cupo_por_id(), obtener_sector(), obtener_sector_activo_de_jefe(), obtener_tipo_comida(), crear_cupo(), modificar_cupo() (+1 more)

### Community 32 - "controllers/configuracion.py"
Cohesion: 0.17
Nodes (6): _configuracion_a_form(), edit(), _form_data(), _render_form(), update(), Template Jinja: configuracion/form.html

### Community 33 - "_responder_resumen"
Cohesion: 0.18
Nodes (6): _comparar_cantidades(), obtener_resumen_comidas(), _responder_resumen(), resumen_autorizaciones(), resumen_entregas(), resumen_pedidos()

### Community 34 - "test_tipos_menu_controller.py"
Cohesion: 0.13
Nodes (8): client(), _login(), test_acceso_no_autenticado_redirige_a_login(), test_alta_tipo_menu_flujo(), test_edicion_tipo_menu_flujo(), test_listado_tipos_menu_y_filtros(), test_retiro_tipo_menu_sin_y_con_asociaciones(), test_roles_no_administradores_responden_403()

### Community 35 - "personal/services.py"
Cohesion: 0.08
Nodes (14): find_personal_by_id(), get_personal_by_dni_excluyendo_id(), _agregar_rechazo(), _catalogos_para_importacion(), crear_personal(), crear_personal_operativo(), modificar_personal(), _normalizar_nombre_csv() (+6 more)

### Community 36 - "tipos_menu.py"
Cohesion: 0.19
Nodes (7): create(), delete(), _form_data(), _get_tipo_menu_or_404(), update(), Template Jinja: tipos_menu/form.html, Template Jinja: tipos_menu/index.html

### Community 37 - "controllers/sectores.py"
Cohesion: 0.12
Nodes (13): confirm_delete(), create(), delete(), edit(), _form_data(), _get_sector_or_404(), index(), new() (+5 more)

### Community 38 - "cupos/validators.py"
Cohesion: 0.24
Nodes (4): _filtro_id(), _id_valido(), validar_cupo(), validar_filtros_api()

### Community 39 - "_pedido"
Cohesion: 0.25
Nodes (3): _pedido(), test_seed_conserva_ediciones_bajas_y_configuracion(), test_seed_fechas_relativas_en_cambio_de_anio_y_mes()

### Community 40 - "seed_database"
Cohesion: 0.18
Nodes (7): _get_or_create(), seed_database(), caso(), ensure(), persona(), test_seed_crea_desayuno_de_quirofano_hoy_autorizado_y_entregado(), test_seed_revierte_altas_si_falla_el_commit()

### Community 41 - "test_api_seguridad.py"
Cohesion: 0.04
Nodes (26): _rutas_api(), test_admin_solo_inicia_sesion_por_html(), test_alimentacion_crea_residente_y_comedor_no_modifica(), test_api_sectores_es_json_y_conserva_inactivos(), test_api_siempre_responde_json_y_no_expone_formularios(), test_cabecera_invalida_responde_401(), test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt(), test_catalogos_devuelven_datos_completos() (+18 more)

### Community 42 - "auth/services.py"
Cohesion: 0.14
Nodes (8): token_esta_revocado(), _check_password(), generar_token_api(), revocar_token_api(), verificar_token_api(), TokenRevocado, find_user_by_id(), test_logout_revoca_token_en_base()

### Community 43 - "configuracion/__init__.py"
Cohesion: 0.13
Nodes (6): estado_mantenimiento(), serializar_configuracion(), show(), es_ruta_bloqueable(), register_mantenimiento(), bloquear_api_en_mantenimiento()

### Community 44 - "modificar_pedido"
Cohesion: 0.22
Nodes (5): obtener_pedido_por_id(), pedido_tiene_historial(), _fecha_de_registro(), modificar_pedido(), _obtener_regulares_y_validar_duplicados()

### Community 45 - "test_seed_sql_pgadmin.py"
Cohesion: 0.17
Nodes (8): _filas(), carga_sql(), cargar(), _ejecutar(), test_sql_conserva_seed_python_preexistente(), test_sql_error_revierte_toda_la_carga(), test_sql_fechas_relativas_en_limites_de_calendario(), test_sql_sin_ids_fijos_y_equivalencia_con_python()

### Community 46 - "db"
Cohesion: 0.15
Nodes (12): environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+4 more)

### Community 47 - "catalogos/services.py"
Cohesion: 0.17
Nodes (4): obtener_tipos_menu(), obtener_tipos_personal(), menu_types(), personnel_types()

### Community 48 - "roles_required"
Cohesion: 0.07
Nodes (13): serializar_cupo(), validar_filtros_api(), reject_request(), update_authorization(), create_quota(), index(), show_cupo(), update_quota() (+5 more)

### Community 49 - "pedidos/validators.py"
Cohesion: 0.23
Nodes (5): validar_datos_pedido(), _validar_fecha_iso(), _validar_id_persona(), _validar_personas(), validar_reemplazo_pedido()

### Community 50 - "test_sectores_activo.py"
Cohesion: 0.11
Nodes (7): _entero_positivo(), validar_filtros_listado(), test_alta_sector_informa_error_en_activo(), test_filtro_activo_distingue_sectores(), test_sector_con_jefe_activo_no_se_desactiva_ni_retira(), test_sector_con_jefe_inactivo_se_desactiva_conservando_asociacion(), test_seed_funciona_con_sector_activo()

### Community 52 - "validar_tipo_menu"
Cohesion: 0.11
Nodes (9): validar_tipo_menu(), test_crear_tipo_menu_duplicado_inactivo_informa_estado(), test_crear_y_modificar_tipo_menu(), test_retiro_sin_asociaciones_elimina_fila(), test_validar_tipo_menu_datos_validos(), test_validar_tipo_menu_estado_invalido(), test_validar_tipo_menu_inactivo(), test_validar_tipo_menu_nombre_demasiado_largo() (+1 more)

### Community 53 - "pytest"
Cohesion: 0.16
Nodes (9): ImportacionCsvError, importar_personal_csv(), _archivo_csv(), _crear_catalogos(), test_importacion_completa_exitosa(), test_importacion_descarta_sector_de_residente(), test_importacion_parcial_reporta_cada_rechazo(), test_importacion_rechaza_cabecera_anterior() (+1 more)

### Community 54 - "evaluar_retiro"
Cohesion: 0.33
Nodes (3): tiene_asociaciones(), evaluar_retiro(), retirar_sector()

### Community 55 - "User"
Cohesion: 0.06
Nodes (20): hash_password(), Rol, User, get_jefes_en_otro_sector(), get_sector_by_id(), get_users_by_ids(), listar_jefes_servicio(), tiene_jefes_activos() (+12 more)

### Community 56 - "resumenes/services.py"
Cohesion: 0.12
Nodes (8): obtener_sector_activo_de_jefe(), delete_pedido(), obtener_detalle_pedido(), obtener_pedidos(), validar_filtros_pedidos(), get_pedido(), get_pedidos(), soft_delete_pedido()

### Community 57 - "sectores/validators.py"
Cohesion: 0.20
Nodes (5): crear_sector(), _hay_jefes_nuevos(), modificar_sector(), validar_ids_jefes(), validar_sector()

### Community 58 - "users/validators.py"
Cohesion: 0.31
Nodes (4): _id_positivo(), _texto(), validar_alta_usuario(), validar_modificacion_usuario()

### Community 59 - "tipos_menu/validators.py"
Cohesion: 0.25
Nodes (3): _entero_positivo(), validar_filtros_listado(), test_validar_filtros_listado()

### Community 60 - "autenticar_peticion_api"
Cohesion: 0.25
Nodes (6): autenticar_peticion_api(), decorate(), token_required(), wrapped(), register_hooks(), check_web_authentication()

### Community 61 - "personal_admin.py"
Cohesion: 0.11
Nodes (14): listar_tipos_personal(), listar_sectores_activos(), create(), delete(), edit(), _form_data(), import_file(), import_page() (+6 more)

### Community 62 - "layout.js"
Cohesion: 0.31
Nodes (4): guardarPreferencia(), isSidebarHidden(), setSidebarHidden(), syncDesktopToggle()

### Community 64 - "crear_pedido"
Cohesion: 0.25
Nodes (4): obtener_personal_por_ids(), crear_pedido(), _obtener_personal_valido(), _respuesta_error()

### Community 66 - "TipoMenu"
Cohesion: 0.09
Nodes (14): TipoMenu, contar_personal_asociado(), contar_solicitudes_asociadas(), get_tipo_menu_by_id(), get_tipo_menu_by_nombre(), listar_tipos_menu(), tiene_asociaciones(), crear_tipo_menu() (+6 more)

### Community 69 - "entregas.py"
Cohesion: 0.07
Nodes (14): consultar_resumen_entregas(), listar_entregas(), obtener_detalle_entrega(), obtener_resumen_entregas(), registrar_entrega(), serializar_entrega(), _serializar_entrega_registro(), _serializar_persona() (+6 more)

### Community 71 - "_obtener_comidas_y_cupos"
Cohesion: 0.33
Nodes (3): bloquear_cupos(), obtener_comidas_por_nombre(), _obtener_comidas_y_cupos()

### Community 72 - "config.py"
Cohesion: 0.15
Nodes (6): Config, DevelopmentConfig, ProductionConfig, TestingConfig, app_sql(), test_produccion_requiere_secreto_de_entorno()

### Community 83 - "_rechazar"
Cohesion: 0.25
Nodes (4): obtener_estado_confirmado(), _obtener_estado_confirmado(), _obtener_sector(), _rechazar()

## Knowledge Gaps
- **12 isolated node(s):** `web`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Diagrama/Recurso: favicon.webp`, `Diagrama/Recurso: hospital 2.jpg`, `Diagrama/Recurso: hospital 3.jpg` (+7 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 867 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `TipoMenu` connect `TipoMenu` to `database.py`, `Sector`, `personal/services.py`, `test_tipos_menu_controller.py`, `test_comidas_autorizadas_api.py`, `tipo_personal.py`, `validar_tipo_menu`, `pytest`, `authorizations/services.py`, `pedidos/services.py`, `test_personal_import_web.py`?**
  _High betweenness centrality (0.033) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `BaseModel` (e.g. with `seed_database()` and `app()`) actually correct?**
  _`BaseModel` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `web`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Diagrama/Recurso: favicon.webp` to the rest of the system?**
  _12 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `database.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08408249603384453 - nodes in this community are weakly interconnected._
- **Why does `roles_required()` connect `roles_required` to `validar_filtros_autorizacion`, `_responder_resumen`, `entregas.py`, `controllers/auth.py`, `listar_pedidos_autorizacion`, `roles_required`, `configuracion/__init__.py`, `catalogos/services.py`, `resumenes/services.py`, `_sesion`, `serializar_usuario_api`, `autenticar_peticion_api`?**
  _High betweenness centrality (0.031) - this node is a cross-community bridge._
- **Are the 29 inferred relationships involving `Sector` (e.g. with `listar_personal()` and `_catalogos_para_importacion()`) actually correct?**
  _`Sector` has 29 INFERRED edges - model-reasoned connections that need verification._
- **Should `validar_filtros_autorizacion` be split into smaller, more focused modules?**
  _Cohesion score 0.0967741935483871 - nodes in this community are weakly interconnected._