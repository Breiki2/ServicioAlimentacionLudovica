# Graph Report - code  (2026-11-02)

## Corpus Check
- 161 files · ~77,097 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 9 file(s) not represented in the graph (top: (none) 5, .css 3, .ico 1)

## Summary
- 1788 nodes · 3724 edges · 105 communities (72 shown, 33 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 249 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0f26a21d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- database.py
- validar_filtros_autorizacion
- listar_tipos_personal
- test_entregas_api.py
- test_pedidos_api.py
- models/__init__.py
- controllers/auth.py
- listar_pedidos_autorizacion
- users/services.py
- test_cupos_api.py
- roles_required
- web/__init__.py
- comidas_autorizadas/services.py
- obtener_sector_utilizable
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
- test_seed_integral.py
- _sesion
- controllers/sectores.py
- menu_types
- _cliente_autenticado
- test_personal_import_web.py
- test_configuracion.py
- modificar_cupo
- TheWelcome.vue
- _responder_resumen
- test_tipos_menu_controller.py
- TipoMenu
- tipos_menu.py
- _get_sector_or_404
- listar_jefes_servicio
- personal/services.py
- seed_database
- test_api_seguridad.py
- auth/services.py
- index
- modificar_pedido
- test_seed_sql_pgadmin.py
- db
- modificar_sector
- show_cupo
- pedidos/validators.py
- test_sectores_activo.py
- _ErrorPedido
- validar_tipo_menu
- pytest
- evaluar_retiro
- conftest.py
- resumenes/services.py
- update
- users/validators.py
- tipos_menu/validators.py
- autenticar_peticion_api
- personal_admin.py
- layout.js
- me
- crear_pedido
- generar_fechas
- evaluar_retiro
- _obtener_regulares_y_validar_duplicados
- _obtener_personal_valido
- entregas.py
- _reemplazar_solicitudes
- _obtener_comidas_y_cupos
- update_authorization
- get_sector_by_id
- test_configuracion_api.py
- test_configuracion_controller.py
- portal
- tsconfig.app.json
- admin_required
- sectores/validators.py
- _rechazar
- personal/__init__.py
- _condiciones_pedidos_autorizacion
- delete
- client
- tsconfig.json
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
- None detected.

## Hyperedges (group relationships)
- **Interfaz Privada de Administración en Flask/Jinja** — admin_src_web_templates_layout_layout, admin_src_web_templates_users_index_index, admin_src_web_templates_sectores_index_index, admin_src_web_templates_personal_index_index [INFERRED 0.85]

## Communities (105 total, 33 thin omitted)

### Community 0 - "database.py"
Cohesion: 0.07
Nodes (8): BaseModel, SoftDeleteMixin, TimestampMixin, Configuracion, test_crear_tipo_menu_duplicado_inactivo_informa_estado(), test_crear_y_modificar_tipo_menu(), test_api_importacion_requiere_administrador(), Circuito de Gestión de Comidas: Solicitud, Autorización y Entrega

### Community 1 - "validar_filtros_autorizacion"
Cohesion: 0.11
Nodes (10): _validar_fecha(), validar_filtros_autorizacion(), _validar_id(), validar_fecha_comidas_persona(), validar_filtros_comidas_autorizadas(), _es_id(), validar_entrega(), validar_filtros_resumen_entregas() (+2 more)

### Community 2 - "listar_tipos_personal"
Cohesion: 0.17
Nodes (4): listar_tipos_menu(), listar_tipos_personal(), obtener_tipos_menu(), obtener_tipos_personal()

### Community 3 - "test_entregas_api.py"
Cohesion: 0.06
Nodes (29): _cantidad_entregas(), _cuerpo(), _entrega_de(), _post(), test_autentica_antes_de_validar(), test_cuerpo_invalido(), test_detalle_entrega_devuelve_la_estructura_del_registro(), test_detalle_entrega_inexistente_responde_404() (+21 more)

### Community 4 - "test_pedidos_api.py"
Cohesion: 0.06
Nodes (29): _crear_pedido_con_compromisos(), _payload(), pedido_editable(), _preparar_pedido(), _solicitudes_activas(), test_cuenta_una_vez_autorizaciones_y_entregas_distintas(), test_delete_sigue_funcionando_con_bloqueo_de_pedido(), test_endpoint_aplica_la_misma_lista_a_cada_comida() (+21 more)

### Community 5 - "models/__init__.py"
Cohesion: 0.05
Nodes (27): CreationTimestampMixin, listar_entregas(), obtener_entrega(), Autorizacion, Cupo, Entrega, Estado, Operacion (+19 more)

### Community 6 - "controllers/auth.py"
Cohesion: 0.08
Nodes (15): AuthError, IncorrectPasswordError, _autenticar(), autenticar_admin(), autenticar_api(), validar_credenciales(), AdminCannotUseApiError, UserBlockedError (+7 more)

### Community 7 - "listar_pedidos_autorizacion"
Cohesion: 0.22
Nodes (4): resumir_solicitudes_por_pedido(), listar_pedidos_autorizacion(), get_authorization_detail(), list_authorizations()

### Community 8 - "users/services.py"
Cohesion: 0.07
Nodes (23): hash_password(), Rol, User, EmailAlreadyExistsError, find_rol_by_nombre(), find_sector_id_by_user_id(), find_user_by_dni(), find_user_by_email() (+15 more)

### Community 9 - "test_cupos_api.py"
Cohesion: 0.07
Nodes (18): _crear_cupo(), datos_cupo(), test_alimentacion_crea_cupo(), test_alimentacion_modifica_cupo(), test_alimentacion_y_comedor_obtienen_detalle(), test_cupo_inexistente_responde_404(), test_datos_invalidos_responden_400(), test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno() (+10 more)

### Community 10 - "roles_required"
Cohesion: 0.06
Nodes (16): serializar_usuario_api(), validar_filtros_personal(), validar_id_recurso(), validar_filtros_api(), me(), reject_request(), show_cupo(), roles_required() (+8 more)

### Community 11 - "web/__init__.py"
Cohesion: 0.15
Nodes (5): Config, DevelopmentConfig, ProductionConfig, TestingConfig, test_produccion_requiere_secreto_de_entorno()

### Community 12 - "comidas_autorizadas/services.py"
Cohesion: 0.13
Nodes (10): _condiciones_comidas_autorizadas(), consultar_comidas_autorizadas(), listar_comidas_autorizadas(), obtener_comidas_autorizadas_persona(), _serializar_comida(), _serializar_persona(), _serializar_totales(), obtener_elementos_por_pagina() (+2 more)

### Community 13 - "obtener_sector_utilizable"
Cohesion: 0.20
Nodes (6): crear_personal(), crear_personal_operativo(), _como_texto(), _validar_id(), validar_personal(), obtener_sector_utilizable()

### Community 14 - "test_users_controller.py"
Cohesion: 0.08
Nodes (16): _login_admin(), _login_jefe(), test_users_create_exitoso(), test_users_create_jefe_servicio_con_sector(), test_users_create_validaciones(), test_users_delete_administrador_rechazado(), test_users_edit_y_update(), test_users_index_filtros_y_orden() (+8 more)

### Community 15 - "test_resumenes_api.py"
Cohesion: 0.08
Nodes (15): test_agrupamiento_con_filtros_y_sin_resultados(), test_agrupamiento_invalido(), test_agrupamientos(), test_alcance_del_jefe(), test_autentica_antes_de_validar(), test_detalle_existente_separa_pedidas_y_autorizadas(), test_excluye_pedidos_eliminados(), test_filtros_invalidos() (+7 more)

### Community 16 - "edit"
Cohesion: 0.25
Nodes (4): confirm_delete(), edit(), _get_tipo_menu_or_404(), new()

### Community 17 - "error.py"
Cohesion: 0.13
Nodes (12): bad_request(), _build_response(), conflict(), forbidden(), http_exception(), HTTPError, internal_server_error(), method_not_allowed() (+4 more)

### Community 18 - "test_comidas_autorizadas_api.py"
Cohesion: 0.11
Nodes (13): _get(), test_alimentacion_tambien_consulta(), test_autentica_antes_de_validar(), test_filtros_combinables(), test_filtros_invalidos_o_ausentes(), test_listado_por_fecha_solo_autorizadas_y_totales(), test_paginacion_configurable_con_totales_completos(), test_persona_con_decision_revertida_no_tiene_comidas() (+5 more)

### Community 19 - "test_sectores_jefes_web.py"
Cohesion: 0.07
Nodes (23): get_configuracion(), _guardar(), _sesion(), test_administrador_guarda_el_mensaje(), test_el_mensaje_guardado_se_muestra_en_el_formulario(), test_el_mensaje_se_guarda_sin_espacios_en_los_extremos(), test_formulario_valida_en_cliente_el_mensaje_obligatorio(), test_modificar_un_mensaje_existente() (+15 more)

### Community 20 - "web/__init__.py"
Cohesion: 0.10
Nodes (10): ensure_created(), init_app(), reset_db(), register_api_blueprints(), register_blueprints(), create_app(), reset_db(), seed_db() (+2 more)

### Community 21 - "test_sectores_jefes.py"
Cohesion: 0.16
Nodes (12): _asignar(), _crear_sector(), _crear_usuarios(), test_asigna_un_jefe_sin_sector_a_sector_activo(), test_asigna_varios_jefes_al_mismo_sector(), test_reactivar_y_asignar_en_el_mismo_envio(), test_rechaza_jefe_activo_en_sector_inactivo(), test_rechaza_jefe_asociado_a_otro_sector() (+4 more)

### Community 23 - "authorizations/services.py"
Cohesion: 0.09
Nodes (13): listar_solicitudes_activas(), obtener_datos_generales_pedido(), obtener_detalle_para_autorizacion(), obtener_estado_por_nombre(), obtener_pedido_activo(), obtener_ultima_autorizacion(), pedido_tiene_autorizaciones_positivas(), serializar_detalle_autorizacion() (+5 more)

### Community 24 - "test_seed_integral.py"
Cohesion: 0.13
Nodes (9): _login(), _pedido(), _persona(), test_csv_de_demostracion_informa_altas_y_rechazos(), test_seed_conserva_ediciones_bajas_y_configuracion(), test_seed_fechas_relativas_en_cambio_de_anio_y_mes(), test_seed_integridad_del_circuito_y_catalogos(), test_seed_permite_modificar_y_autorizar_por_http() (+1 more)

### Community 25 - "_sesion"
Cohesion: 0.07
Nodes (16): estado_mantenimiento(), es_ruta_bloqueable(), bloquear_api_en_mantenimiento(), _activar(), client(), _guardar_desde_settings(), _sesion(), test_activar_bloquea_la_api_con_el_mensaje() (+8 more)

### Community 26 - "controllers/sectores.py"
Cohesion: 0.20
Nodes (10): Template Jinja: auth/login.html, Template Jinja: auth/me.html, Template Jinja: templates/error.html, Template Jinja: templates/home.html, Template Jinja: templates/layout.html, Template Jinja: sectores/delete.html, Template Jinja: sectores/form.html, Template Jinja: sectores/index.html (+2 more)

### Community 28 - "_cliente_autenticado"
Cohesion: 0.17
Nodes (6): _cliente_autenticado(), test_baja_sin_historial_es_logica(), test_comedor_no_puede_dar_de_baja(), test_jefe_no_puede_retirar_personal_ajeno_ni_residentes(), test_jefe_sin_sector_no_puede_dar_de_baja(), test_persona_inexistente_responde_404()

### Community 29 - "test_personal_import_web.py"
Cohesion: 0.18
Nodes (7): _crear_catalogos(), _csv(), _sesion_admin(), test_importacion_administrativa_no_se_expone_en_api(), test_pantalla_html_identifica_personas_no_importadas(), test_pantalla_html_muestra_informe(), test_pantalla_html_muestra_listado_y_alta()

### Community 30 - "test_configuracion.py"
Cohesion: 0.05
Nodes (19): actualizar_configuracion(), obtener_configuracion(), serializar_configuracion(), _normalizar_modo_mantenimiento(), validar_configuracion(), show(), _configuracion_a_form(), edit() (+11 more)

### Community 31 - "modificar_cupo"
Cohesion: 0.09
Nodes (12): max_cantidad_autorizada_o_entregada(), obtener_cupo(), obtener_cupo_por_id(), obtener_sector(), obtener_sector_activo_de_jefe(), obtener_tipo_comida(), crear_cupo(), modificar_cupo() (+4 more)

### Community 32 - "TheWelcome.vue"
Cohesion: 0.11
Nodes (3): app, router, useCounterStore

### Community 33 - "_responder_resumen"
Cohesion: 0.28
Nodes (4): _responder_resumen(), resumen_autorizaciones(), resumen_entregas(), resumen_pedidos()

### Community 34 - "test_tipos_menu_controller.py"
Cohesion: 0.15
Nodes (6): _login(), test_acceso_no_autenticado_redirige_a_login(), test_alta_tipo_menu_flujo(), test_edicion_tipo_menu_flujo(), test_listado_tipos_menu_y_filtros(), test_roles_no_administradores_responden_403()

### Community 35 - "TipoMenu"
Cohesion: 0.08
Nodes (15): Personal, TipoMenu, TipoPersonal, get_personal_by_dni(), get_tipo_menu_by_id(), get_tipo_personal_by_id(), listar_personal(), get_tipo_menu_by_id() (+7 more)

### Community 36 - "tipos_menu.py"
Cohesion: 0.21
Nodes (7): create(), _form_data(), _render_form(), update(), Template Jinja: tipos_menu/delete.html, Template Jinja: tipos_menu/form.html, Template Jinja: tipos_menu/index.html

### Community 37 - "_get_sector_or_404"
Cohesion: 0.22
Nodes (5): confirm_delete(), edit(), _get_sector_or_404(), new(), _render_form()

### Community 38 - "listar_jefes_servicio"
Cohesion: 0.25
Nodes (4): listar_jefes_servicio(), listar_sectores(), obtener_listado_sectores(), index()

### Community 39 - "personal/services.py"
Cohesion: 0.12
Nodes (8): _agregar_rechazo(), _catalogos_para_importacion(), _normalizar_nombre_csv(), obtener_listado_personal(), obtener_personal_sector(), obtener_personal_visible(), _resolver_fila_csv(), serializar_personal()

### Community 40 - "seed_database"
Cohesion: 0.18
Nodes (7): _get_or_create(), seed_database(), caso(), ensure(), persona(), test_seed_crea_desayuno_de_quirofano_hoy_autorizado_y_entregado(), test_seed_revierte_altas_si_falla_el_commit()

### Community 41 - "test_api_seguridad.py"
Cohesion: 0.04
Nodes (26): _rutas_api(), test_admin_solo_inicia_sesion_por_html(), test_alimentacion_crea_residente_y_comedor_no_modifica(), test_api_sectores_es_json_y_conserva_inactivos(), test_api_siempre_responde_json_y_no_expone_formularios(), test_cabecera_invalida_responde_401(), test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt(), test_catalogos_devuelven_datos_completos() (+18 more)

### Community 42 - "auth/services.py"
Cohesion: 0.14
Nodes (8): token_esta_revocado(), _check_password(), generar_token_api(), revocar_token_api(), verificar_token_api(), TokenRevocado, find_user_by_id(), test_logout_revoca_token_en_base()

### Community 43 - "index"
Cohesion: 0.33
Nodes (3): listar_tipos_menu(), obtener_listado_tipos_menu(), index()

### Community 44 - "modificar_pedido"
Cohesion: 0.22
Nodes (4): obtener_pedido_por_id(), pedido_tiene_historial(), modificar_pedido(), update_pedido()

### Community 45 - "test_seed_sql_pgadmin.py"
Cohesion: 0.11
Nodes (11): _filas(), app_sql(), carga_sql(), cargar(), _ejecutar(), test_sql_conserva_seed_python_preexistente(), test_sql_error_revierte_toda_la_carga(), test_sql_fechas_relativas_en_limites_de_calendario() (+3 more)

### Community 46 - "db"
Cohesion: 0.15
Nodes (12): environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+4 more)

### Community 47 - "modificar_sector"
Cohesion: 0.17
Nodes (6): get_jefes_en_otro_sector(), get_users_by_ids(), _hay_jefes_nuevos(), modificar_sector(), _validar_jefes(), validar_ids_jefes()

### Community 48 - "show_cupo"
Cohesion: 0.12
Nodes (7): listar_cupos(), obtener_listado_cupos(), serializar_cupo(), validar_filtros_api(), create_quota(), index(), update_quota()

### Community 49 - "pedidos/validators.py"
Cohesion: 0.21
Nodes (6): validar_datos_pedido(), _validar_fecha_iso(), validar_filtros_pedidos(), _validar_id_persona(), _validar_personas(), validar_reemplazo_pedido()

### Community 50 - "test_sectores_activo.py"
Cohesion: 0.17
Nodes (4): test_alta_sector_informa_error_en_activo(), test_sector_con_jefe_activo_no_se_desactiva_ni_retira(), test_sector_con_jefe_inactivo_se_desactiva_conservando_asociacion(), test_seed_funciona_con_sector_activo()

### Community 52 - "validar_tipo_menu"
Cohesion: 0.12
Nodes (9): get_tipo_menu_by_nombre(), crear_tipo_menu(), modificar_tipo_menu(), validar_tipo_menu(), test_validar_tipo_menu_datos_validos(), test_validar_tipo_menu_estado_invalido(), test_validar_tipo_menu_inactivo(), test_validar_tipo_menu_nombre_demasiado_largo() (+1 more)

### Community 53 - "pytest"
Cohesion: 0.16
Nodes (9): ImportacionCsvError, importar_personal_csv(), _archivo_csv(), _crear_catalogos(), test_importacion_completa_exitosa(), test_importacion_descarta_sector_de_residente(), test_importacion_parcial_reporta_cada_rechazo(), test_importacion_rechaza_cabecera_anterior() (+1 more)

### Community 54 - "evaluar_retiro"
Cohesion: 0.33
Nodes (3): tiene_asociaciones(), tiene_jefes_activos(), evaluar_retiro()

### Community 55 - "conftest.py"
Cohesion: 0.24
Nodes (4): app(), bearer_headers(), headers(), password_hash_api()

### Community 56 - "resumenes/services.py"
Cohesion: 0.10
Nodes (10): obtener_sector_activo_de_jefe(), delete_pedido(), obtener_detalle_pedido(), obtener_pedidos(), consultar_cantidades_comidas(), _comparar_cantidades(), obtener_resumen_comidas(), get_pedido() (+2 more)

### Community 57 - "update"
Cohesion: 0.14
Nodes (7): crear_sector(), retirar_sector(), validar_sector(), create(), delete(), _form_data(), update()

### Community 58 - "users/validators.py"
Cohesion: 0.31
Nodes (4): _id_positivo(), _texto(), validar_alta_usuario(), validar_modificacion_usuario()

### Community 59 - "tipos_menu/validators.py"
Cohesion: 0.25
Nodes (3): _entero_positivo(), validar_filtros_listado(), test_validar_filtros_listado()

### Community 60 - "autenticar_peticion_api"
Cohesion: 0.22
Nodes (6): autenticar_peticion_api(), decorate(), token_required(), wrapped(), register_hooks(), check_web_authentication()

### Community 61 - "personal_admin.py"
Cohesion: 0.11
Nodes (13): create(), delete(), edit(), _form_data(), import_file(), import_page(), new(), _personal_form() (+5 more)

### Community 62 - "layout.js"
Cohesion: 0.31
Nodes (4): guardarPreferencia(), isSidebarHidden(), setSidebarHidden(), syncDesktopToggle()

### Community 64 - "crear_pedido"
Cohesion: 0.29
Nodes (3): crear_pedido(), _respuesta_error(), create_pedido()

### Community 66 - "evaluar_retiro"
Cohesion: 0.29
Nodes (4): contar_personal_asociado(), contar_solicitudes_asociadas(), tiene_asociaciones(), evaluar_retiro()

### Community 67 - "_obtener_regulares_y_validar_duplicados"
Cohesion: 0.29
Nodes (3): obtener_solicitudes_del_periodo(), _fecha_de_registro(), _obtener_regulares_y_validar_duplicados()

### Community 69 - "entregas.py"
Cohesion: 0.07
Nodes (18): bloquear_solicitudes_autorizadas(), consultar_resumen_entregas(), listar_entregas(), obtener_detalle_entrega(), obtener_resumen_entregas(), registrar_entrega(), serializar_entrega(), _serializar_entrega_registro() (+10 more)

### Community 71 - "_obtener_comidas_y_cupos"
Cohesion: 0.33
Nodes (3): bloquear_cupos(), obtener_comidas_por_nombre(), _obtener_comidas_y_cupos()

### Community 76 - "portal"
Cohesion: 0.22
Nodes (8): Compile and Hot-Reload for Development, Customize configuration, portal, Project Setup, Recommended Browser Setup, Recommended IDE Setup, Type-Check, Compile and Minify for Production, Type Support for `.vue` Imports in TS

### Community 77 - "tsconfig.app.json"
Cohesion: 0.22
Nodes (8): compilerOptions, noUncheckedIndexedAccess, paths, tsBuildInfoFile, exclude, extends, include, @vue/tsconfig/tsconfig.dom.json

### Community 78 - "admin_required"
Cohesion: 0.08
Nodes (15): listar_roles(), listar_sectores_activos(), index(), create(), delete(), edit(), _form_data(), index() (+7 more)

### Community 80 - "sectores/validators.py"
Cohesion: 0.29
Nodes (3): _entero_positivo(), validar_filtros_listado(), test_filtro_activo_distingue_sectores()

### Community 83 - "_rechazar"
Cohesion: 0.25
Nodes (4): obtener_estado_confirmado(), _obtener_estado_confirmado(), _obtener_sector(), _rechazar()

### Community 86 - "personal/__init__.py"
Cohesion: 0.19
Nodes (5): find_personal_by_id(), get_personal_by_dni_excluyendo_id(), modificar_personal(), soft_delete_personal(), test_error_de_integridad_revierte_la_baja()

### Community 87 - "_condiciones_pedidos_autorizacion"
Cohesion: 0.33
Nodes (3): _condiciones_pedidos_autorizacion(), listar_fechas_con_pedidos(), listar_pedidos_para_autorizacion()

## Knowledge Gaps
- **13 isolated node(s):** `web`, `@vue/tsconfig/tsconfig.dom.json`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Diagrama/Recurso: favicon.webp`, `Diagrama/Recurso: hospital 2.jpg` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 899 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **33 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `roles_required()` connect `roles_required` to `crear_pedido`, `_responder_resumen`, `entregas.py`, `controllers/auth.py`, `listar_pedidos_autorizacion`, `update_authorization`, `comidas_autorizadas/services.py`, `modificar_pedido`, `show_cupo`, `resumenes/services.py`, `_sesion`, `menu_types`, `autenticar_peticion_api`, `test_configuracion.py`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `BaseModel` (e.g. with `seed_database()` and `app()`) actually correct?**
  _`BaseModel` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `web`, `@vue/tsconfig/tsconfig.dom.json`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `database.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06738245094409478 - nodes in this community are weakly interconnected._
- **Why does `TipoMenu` connect `TipoMenu` to `database.py`, `listar_tipos_personal`, `evaluar_retiro`, `test_pedidos_api.py`, `models/__init__.py`, `test_tipos_menu_controller.py`, `personal/services.py`, `index`, `validar_tipo_menu`, `pytest`, `configuracion/services.py`, `authorizations/services.py`, `delete`, `test_personal_import_web.py`?**
  _High betweenness centrality (0.035) - this node is a cross-community bridge._
- **Are the 29 inferred relationships involving `Sector` (e.g. with `listar_personal()` and `_catalogos_para_importacion()`) actually correct?**
  _`Sector` has 29 INFERRED edges - model-reasoned connections that need verification._
- **Should `validar_filtros_autorizacion` be split into smaller, more focused modules?**
  _Cohesion score 0.10846560846560846 - nodes in this community are weakly interconnected._