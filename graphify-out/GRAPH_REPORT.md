# Graph Report - code  (2026-10-26)

## Corpus Check
- 144 files · ~79,583 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 4, .csv 1, .css 1)

## Summary
- 1743 nodes · 3678 edges · 108 communities (71 shown, 37 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 249 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1e2fe7a1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- database.py
- validar_filtros_autorizacion
- TipoMenu
- test_entregas_api.py
- test_pedidos_api.py
- _condiciones_pedidos_autorizacion
- controllers/auth.py
- listar_pedidos_autorizacion
- Sector
- test_cupos_api.py
- roles_required
- admin_required
- obtener_sector_utilizable
- Template Jinja: templates/layout.html
- test_users_controller.py
- test_resumenes_api.py
- obtener_listado_tipos_menu
- error.py
- test_comidas_autorizadas_api.py
- test_sectores_jefes_web.py
- web/__init__.py
- test_sectores_jefes.py
- configuracion/services.py
- authorizations/services.py
- test_seed_integral.py
- _sesion
- pedidos/queries.py
- me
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
- users/exceptions.py
- seed_database
- test_api_seguridad.py
- auth/services.py
- obtener_configuracion
- _obtener_regulares_y_validar_duplicados
- test_seed_sql_pgadmin.py
- db
- catalogos/services.py
- modificar_pedido
- pedidos/validators.py
- test_sectores_activo.py
- crear_tipo_menu
- validar_tipo_menu
- pytest
- evaluar_retiro
- conftest.py
- resumenes/services.py
- sectores/validators.py
- users/validators.py
- tipos_menu/validators.py
- autenticar_peticion_api
- personal_admin.py
- layout.js
- IncorrectPasswordError
- _obtener_personal_valido
- menu_types
- evaluar_retiro
- obtener_tipo_menu
- _rutas_api
- entregas.py
- find_sector_id_by_user_id
- _obtener_comidas_y_cupos
- config.py
- client
- test_configuracion_api.py
- test_configuracion_controller.py
- pedidos/services.py
- decorators.py
- tipos_menu/services.py
- hash_password
- crear_pedido
- _obtener_estado_confirmado
- delete_pedido
- personal/__init__.py
- client
- SoftDeleteMixin
- test_crear_tipo_menu_duplicado_inactivo_informa_estado
- test_crear_y_modificar_tipo_menu
- AGENTS.md: Reglas del Proyecto Ludovica y Rúbrica CRI-01..39
- Guía de Demostración para Evaluación
- Diagrama/Recurso: modelo conceptual v3.jpg
- Diagrama/Recurso: modelo físico v3.jpg
- Diagrama/Recurso: modelo lógico v3.jpg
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
- `pedido()` --calls--> `Pedido`  [INFERRED]
  admin/tests/web/test_entregas_api.py → admin/src/core/models/pedido.py
- `login()` --uses--> `IncorrectPasswordError`  [INFERRED]
  admin/src/web/api/auth.py → admin/src/core/auth/exceptions.py
- `login_post()` --uses--> `IncorrectPasswordError`  [INFERRED]
  admin/src/web/controllers/auth.py → admin/src/core/auth/exceptions.py
- `_autenticar()` --uses--> `User`  [INFERRED]
  admin/src/core/auth/services.py → admin/src/core/models/user.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Modelado de Datos Relacionales: Conceptual, Lógico y Físico** — admin_modelo_conceptual_v3_modelo_conceptual_v3 [EXTRACTED 1.00]
- **Interfaz Privada de Administración en Flask/Jinja** — admin_src_web_templates_layout_layout, admin_src_web_templates_users_index_index, admin_src_web_templates_sectores_index_index, admin_src_web_templates_personal_index_index [INFERRED 0.85]

## Communities (108 total, 37 thin omitted)

### Community 0 - "database.py"
Cohesion: 0.07
Nodes (9): BaseModel, CreationTimestampMixin, TimestampMixin, Configuracion, Operacion, Permiso, ProgramacionPedido, TipoOperacion (+1 more)

### Community 1 - "validar_filtros_autorizacion"
Cohesion: 0.10
Nodes (11): _validar_fecha(), validar_filtros_autorizacion(), _validar_id(), validar_fecha_comidas_persona(), validar_filtros_comidas_autorizadas(), validar_filtros_entregas(), validar_filtros_resumen_entregas(), validar_filtros_resumen() (+3 more)

### Community 2 - "TipoMenu"
Cohesion: 0.06
Nodes (25): listar_entregas(), obtener_entrega(), Autorizacion, Entrega, Estado, Personal, Solicitud, TipoComida (+17 more)

### Community 3 - "test_entregas_api.py"
Cohesion: 0.06
Nodes (29): _cantidad_entregas(), _cuerpo(), _entrega_de(), _post(), test_autentica_antes_de_validar(), test_cuerpo_invalido(), test_detalle_entrega_devuelve_la_estructura_del_registro(), test_detalle_entrega_inexistente_responde_404() (+21 more)

### Community 4 - "test_pedidos_api.py"
Cohesion: 0.05
Nodes (27): _payload(), pedido_editable(), _solicitudes_activas(), test_cuenta_una_vez_autorizaciones_y_entregas_distintas(), test_delete_sigue_funcionando_con_bloqueo_de_pedido(), test_endpoint_guarda_estado_regular_y_excepcion_segun_el_cupo(), test_endpoint_rechaza_comidas_repetidas_en_la_lista(), test_endpoint_rechaza_personal_separado_por_comida() (+19 more)

### Community 5 - "_condiciones_pedidos_autorizacion"
Cohesion: 0.33
Nodes (3): _condiciones_pedidos_autorizacion(), listar_fechas_con_pedidos(), listar_pedidos_para_autorizacion()

### Community 6 - "controllers/auth.py"
Cohesion: 0.14
Nodes (7): autenticar_admin(), validar_credenciales(), UserIsNotAdminError, login(), login_post(), logout(), me()

### Community 7 - "listar_pedidos_autorizacion"
Cohesion: 0.22
Nodes (4): resumir_solicitudes_por_pedido(), listar_pedidos_autorizacion(), get_authorization_detail(), list_authorizations()

### Community 8 - "Sector"
Cohesion: 0.07
Nodes (22): Rol, Sector, User, get_jefes_en_otro_sector(), get_users_by_ids(), listar_jefes_servicio(), listar_sectores(), find_rol_by_nombre() (+14 more)

### Community 9 - "test_cupos_api.py"
Cohesion: 0.07
Nodes (18): _crear_cupo(), datos_cupo(), test_alimentacion_crea_cupo(), test_alimentacion_modifica_cupo(), test_alimentacion_y_comedor_obtienen_detalle(), test_cupo_inexistente_responde_404(), test_datos_invalidos_responden_400(), test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno() (+10 more)

### Community 10 - "roles_required"
Cohesion: 0.07
Nodes (13): serializar_usuario_api(), validar_filtros_personal(), validar_id_recurso(), show_cupo(), roles_required(), create_personal_route(), index_personal(), show_personal() (+5 more)

### Community 11 - "admin_required"
Cohesion: 0.12
Nodes (13): listar_roles(), create(), delete(), edit(), _form_data(), index(), new(), _render_form() (+5 more)

### Community 12 - "obtener_sector_utilizable"
Cohesion: 0.14
Nodes (8): crear_personal(), crear_personal_operativo(), _como_texto(), _validar_id(), validar_personal(), get_sector_by_id(), obtener_sector(), obtener_sector_utilizable()

### Community 13 - "Template Jinja: templates/layout.html"
Cohesion: 0.29
Nodes (7): Template Jinja: auth/login.html, Template Jinja: auth/me.html, Template Jinja: templates/error.html, Template Jinja: templates/home.html, Template Jinja: templates/layout.html, Template Jinja: personal/import.html, Template Jinja: tipos_menu/delete.html

### Community 14 - "test_users_controller.py"
Cohesion: 0.07
Nodes (17): datos(), _login_admin(), _login_jefe(), test_users_create_exitoso(), test_users_create_jefe_servicio_con_sector(), test_users_create_validaciones(), test_users_delete_administrador_rechazado(), test_users_edit_y_update() (+9 more)

### Community 15 - "test_resumenes_api.py"
Cohesion: 0.08
Nodes (15): test_agrupamiento_con_filtros_y_sin_resultados(), test_agrupamiento_invalido(), test_agrupamientos(), test_alcance_del_jefe(), test_autentica_antes_de_validar(), test_detalle_existente_separa_pedidas_y_autorizadas(), test_excluye_pedidos_eliminados(), test_filtros_invalidos() (+7 more)

### Community 17 - "error.py"
Cohesion: 0.13
Nodes (12): bad_request(), _build_response(), conflict(), forbidden(), http_exception(), HTTPError, internal_server_error(), method_not_allowed() (+4 more)

### Community 18 - "test_comidas_autorizadas_api.py"
Cohesion: 0.11
Nodes (13): _get(), test_alimentacion_tambien_consulta(), test_autentica_antes_de_validar(), test_filtros_combinables(), test_filtros_invalidos_o_ausentes(), test_listado_por_fecha_solo_autorizadas_y_totales(), test_paginacion_configurable_con_totales_completos(), test_persona_con_decision_revertida_no_tiene_comidas() (+5 more)

### Community 19 - "test_sectores_jefes_web.py"
Cohesion: 0.06
Nodes (26): get_configuracion(), actualizar_configuracion(), test_mantenimiento_exige_token_antes_del_bloqueo(), test_paginacion_configurada_se_aplica_a_consultas_api(), _guardar(), _sesion(), test_administrador_guarda_el_mensaje(), test_el_mensaje_guardado_se_muestra_en_el_formulario() (+18 more)

### Community 20 - "web/__init__.py"
Cohesion: 0.10
Nodes (10): ensure_created(), init_app(), reset_db(), register_api_blueprints(), register_blueprints(), create_app(), reset_db(), seed_db() (+2 more)

### Community 21 - "test_sectores_jefes.py"
Cohesion: 0.16
Nodes (12): _asignar(), _crear_sector(), _crear_usuarios(), test_asigna_un_jefe_sin_sector_a_sector_activo(), test_asigna_varios_jefes_al_mismo_sector(), test_reactivar_y_asignar_en_el_mismo_envio(), test_rechaza_jefe_activo_en_sector_inactivo(), test_rechaza_jefe_asociado_a_otro_sector() (+4 more)

### Community 22 - "configuracion/services.py"
Cohesion: 0.06
Nodes (16): bloquear_solicitudes_autorizadas(), _condiciones_comidas_autorizadas(), consultar_comidas_autorizadas(), listar_comidas_autorizadas(), obtener_comidas_autorizadas_persona(), _serializar_comida(), _serializar_persona(), _serializar_totales() (+8 more)

### Community 23 - "authorizations/services.py"
Cohesion: 0.07
Nodes (15): listar_solicitudes_activas(), obtener_datos_generales_pedido(), obtener_detalle_para_autorizacion(), obtener_estado_por_nombre(), obtener_pedido_activo(), obtener_ultima_autorizacion(), pedido_tiene_autorizaciones_positivas(), serializar_detalle_autorizacion() (+7 more)

### Community 24 - "test_seed_integral.py"
Cohesion: 0.13
Nodes (10): _filas(), _login(), _pedido(), _persona(), test_csv_de_demostracion_informa_altas_y_rechazos(), test_seed_conserva_ediciones_bajas_y_configuracion(), test_seed_integridad_del_circuito_y_catalogos(), test_seed_permite_modificar_y_autorizar_por_http() (+2 more)

### Community 25 - "_sesion"
Cohesion: 0.07
Nodes (16): estado_mantenimiento(), es_ruta_bloqueable(), register_mantenimiento(), bloquear_api_en_mantenimiento(), _activar(), _guardar_desde_settings(), _sesion(), test_activar_bloquea_la_api_con_el_mensaje() (+8 more)

### Community 26 - "pedidos/queries.py"
Cohesion: 0.11
Nodes (7): Cupo, Pedido, listar_pedidos_por_sector(), obtener_pedido_detalle(), _persistir_programacion(), test_endpoint_aplica_la_misma_lista_a_cada_comida(), test_baja_sin_sesion_responde_401_antes_de_buscar()

### Community 28 - "_cliente_autenticado"
Cohesion: 0.15
Nodes (7): _cliente_autenticado(), test_baja_con_historial_desactiva_sin_ocultar(), test_baja_sin_historial_es_logica(), test_comedor_no_puede_dar_de_baja(), test_jefe_no_puede_retirar_personal_ajeno_ni_residentes(), test_jefe_sin_sector_no_puede_dar_de_baja(), test_persona_inexistente_responde_404()

### Community 29 - "test_personal_import_web.py"
Cohesion: 0.17
Nodes (8): _crear_catalogos(), _csv(), _sesion_admin(), test_api_importacion_requiere_administrador(), test_importacion_administrativa_no_se_expone_en_api(), test_pantalla_html_identifica_personas_no_importadas(), test_pantalla_html_muestra_informe(), test_pantalla_html_muestra_listado_y_alta()

### Community 30 - "test_configuracion.py"
Cohesion: 0.14
Nodes (7): _normalizar_modo_mantenimiento(), validar_configuracion(), test_actualizar_configuracion_crea_fila_unica(), test_obtener_configuracion_no_crea_fila_si_falta(), test_validar_configuracion_acepta_paginacion_en_rango(), test_validar_configuracion_rechaza_paginacion_fuera_de_rango(), test_validar_configuracion_requiere_mensaje_si_mantenimiento_activo()

### Community 31 - "modificar_cupo"
Cohesion: 0.09
Nodes (11): max_cantidad_autorizada_o_entregada(), obtener_cupo(), obtener_cupo_por_id(), obtener_sector(), obtener_sector_activo_de_jefe(), obtener_tipo_comida(), crear_cupo(), modificar_cupo() (+3 more)

### Community 32 - "controllers/configuracion.py"
Cohesion: 0.15
Nodes (6): _configuracion_a_form(), edit(), _form_data(), _render_form(), update(), Template Jinja: configuracion/form.html

### Community 33 - "_responder_resumen"
Cohesion: 0.28
Nodes (4): _responder_resumen(), resumen_autorizaciones(), resumen_entregas(), resumen_pedidos()

### Community 34 - "test_tipos_menu_controller.py"
Cohesion: 0.16
Nodes (7): _login(), test_acceso_no_autenticado_redirige_a_login(), test_alta_tipo_menu_flujo(), test_edicion_tipo_menu_flujo(), test_listado_tipos_menu_y_filtros(), test_retiro_tipo_menu_sin_y_con_asociaciones(), test_roles_no_administradores_responden_403()

### Community 35 - "personal/services.py"
Cohesion: 0.13
Nodes (8): listar_personal(), _agregar_rechazo(), _catalogos_para_importacion(), _normalizar_nombre_csv(), obtener_listado_personal(), obtener_personal_sector(), _resolver_fila_csv(), serializar_personal()

### Community 36 - "tipos_menu.py"
Cohesion: 0.12
Nodes (12): confirm_delete(), create(), delete(), edit(), _form_data(), _get_tipo_menu_or_404(), index(), new() (+4 more)

### Community 37 - "controllers/sectores.py"
Cohesion: 0.12
Nodes (13): confirm_delete(), create(), delete(), edit(), _form_data(), _get_sector_or_404(), index(), new() (+5 more)

### Community 38 - "cupos/validators.py"
Cohesion: 0.18
Nodes (5): _filtro_id(), _id_valido(), validar_cupo(), validar_filtros_api(), index()

### Community 39 - "users/exceptions.py"
Cohesion: 0.24
Nodes (4): EmailAlreadyExistsError, UserBlockedError, UserError, UserNotFoundError

### Community 40 - "seed_database"
Cohesion: 0.16
Nodes (7): _get_or_create(), seed_database(), caso(), ensure(), persona(), test_seed_crea_desayuno_de_quirofano_hoy_autorizado_y_entregado(), test_seed_fechas_relativas_en_cambio_de_anio_y_mes()

### Community 41 - "test_api_seguridad.py"
Cohesion: 0.05
Nodes (22): test_admin_solo_inicia_sesion_por_html(), test_alimentacion_crea_residente_y_comedor_no_modifica(), test_api_sectores_es_json_y_conserva_inactivos(), test_cabecera_invalida_responde_401(), test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt(), test_catalogos_devuelven_datos_completos(), test_claims_invalidos_no_producen_500(), test_error_http_no_previsto_tambien_es_json() (+14 more)

### Community 42 - "auth/services.py"
Cohesion: 0.12
Nodes (10): token_esta_revocado(), autenticar_api(), generar_token_api(), revocar_token_api(), verificar_token_api(), TokenRevocado, AdminCannotUseApiError, login() (+2 more)

### Community 43 - "obtener_configuracion"
Cohesion: 0.22
Nodes (4): _configuracion_por_defecto(), obtener_configuracion(), serializar_configuracion(), show()

### Community 44 - "_obtener_regulares_y_validar_duplicados"
Cohesion: 0.29
Nodes (3): obtener_solicitudes_del_periodo(), _fecha_de_registro(), _obtener_regulares_y_validar_duplicados()

### Community 45 - "test_seed_sql_pgadmin.py"
Cohesion: 0.11
Nodes (10): app_sql(), carga_sql(), cargar(), _ejecutar(), test_sql_conserva_seed_python_preexistente(), test_sql_error_revierte_toda_la_carga(), test_sql_fechas_relativas_en_limites_de_calendario(), test_sql_recorridos_integrales() (+2 more)

### Community 46 - "db"
Cohesion: 0.15
Nodes (12): environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+4 more)

### Community 47 - "catalogos/services.py"
Cohesion: 0.20
Nodes (3): listar_tipos_menu(), obtener_tipos_menu(), obtener_tipos_personal()

### Community 48 - "modificar_pedido"
Cohesion: 0.29
Nodes (3): modificar_pedido(), _respuesta_error(), update_pedido()

### Community 49 - "pedidos/validators.py"
Cohesion: 0.23
Nodes (5): validar_datos_pedido(), _validar_fecha_iso(), _validar_id_persona(), _validar_personas(), validar_reemplazo_pedido()

### Community 50 - "test_sectores_activo.py"
Cohesion: 0.12
Nodes (8): _entero_positivo(), validar_filtros_listado(), _crear_jefe(), test_alta_sector_informa_error_en_activo(), test_filtro_activo_distingue_sectores(), test_sector_con_jefe_activo_no_se_desactiva_ni_retira(), test_sector_con_jefe_inactivo_se_desactiva_conservando_asociacion(), test_seed_funciona_con_sector_activo()

### Community 51 - "crear_tipo_menu"
Cohesion: 0.33
Nodes (3): get_tipo_menu_by_nombre(), crear_tipo_menu(), modificar_tipo_menu()

### Community 52 - "validar_tipo_menu"
Cohesion: 0.17
Nodes (6): validar_tipo_menu(), test_validar_tipo_menu_datos_validos(), test_validar_tipo_menu_estado_invalido(), test_validar_tipo_menu_inactivo(), test_validar_tipo_menu_nombre_demasiado_largo(), test_validar_tipo_menu_nombre_vacio()

### Community 53 - "pytest"
Cohesion: 0.16
Nodes (9): ImportacionCsvError, importar_personal_csv(), _archivo_csv(), _crear_catalogos(), test_importacion_completa_exitosa(), test_importacion_descarta_sector_de_residente(), test_importacion_parcial_reporta_cada_rechazo(), test_importacion_rechaza_cabecera_anterior() (+1 more)

### Community 54 - "evaluar_retiro"
Cohesion: 0.25
Nodes (4): tiene_asociaciones(), tiene_jefes_activos(), evaluar_retiro(), retirar_sector()

### Community 55 - "conftest.py"
Cohesion: 0.24
Nodes (4): app(), bearer_headers(), headers(), password_hash_api()

### Community 56 - "resumenes/services.py"
Cohesion: 0.11
Nodes (9): obtener_sector_activo_de_jefe(), obtener_detalle_pedido(), obtener_pedidos(), validar_filtros_pedidos(), consultar_cantidades_comidas(), _comparar_cantidades(), obtener_resumen_comidas(), get_pedido() (+1 more)

### Community 57 - "sectores/validators.py"
Cohesion: 0.13
Nodes (7): crear_sector(), _hay_jefes_nuevos(), modificar_sector(), _validar_jefes(), validar_filtros_api(), validar_ids_jefes(), validar_sector()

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
Cohesion: 0.09
Nodes (15): listar_tipos_personal(), listar_sectores_activos(), create(), delete(), edit(), _form_data(), import_file(), import_page() (+7 more)

### Community 62 - "layout.js"
Cohesion: 0.31
Nodes (4): guardarPreferencia(), isSidebarHidden(), setSidebarHidden(), syncDesktopToggle()

### Community 66 - "evaluar_retiro"
Cohesion: 0.29
Nodes (4): contar_personal_asociado(), contar_solicitudes_asociadas(), tiene_asociaciones(), evaluar_retiro()

### Community 68 - "_rutas_api"
Cohesion: 0.25
Nodes (4): _rutas_api(), test_api_siempre_responde_json_y_no_expone_formularios(), test_cookie_administrativa_no_autentica_la_api(), test_toda_la_api_exige_bearer_antes_de_procesar_datos()

### Community 69 - "entregas.py"
Cohesion: 0.08
Nodes (16): consultar_resumen_entregas(), obtener_detalle_entrega(), obtener_resumen_entregas(), registrar_entrega(), _serializar_entrega_registro(), _serializar_persona(), _es_id(), validar_entrega() (+8 more)

### Community 71 - "_obtener_comidas_y_cupos"
Cohesion: 0.33
Nodes (3): bloquear_cupos(), obtener_comidas_por_nombre(), _obtener_comidas_y_cupos()

### Community 72 - "config.py"
Cohesion: 0.18
Nodes (4): Config, DevelopmentConfig, ProductionConfig, TestingConfig

### Community 77 - "pedidos/services.py"
Cohesion: 0.18
Nodes (3): _ErrorPedido, _obtener_sector(), _rechazar()

### Community 80 - "hash_password"
Cohesion: 0.15
Nodes (7): _autenticar(), _check_password(), hash_password(), find_user_by_email(), crear_user(), crear_usuario(), test_logout_sigue_revocado_en_otra_instancia()

### Community 81 - "crear_pedido"
Cohesion: 0.25
Nodes (3): crear_pedido(), generar_fechas(), create_pedido()

### Community 84 - "delete_pedido"
Cohesion: 0.15
Nodes (6): obtener_pedido_por_id(), obtener_solicitudes_por_pedido(), pedido_tiene_historial(), delete_pedido(), _reemplazar_solicitudes(), soft_delete_pedido()

### Community 86 - "personal/__init__.py"
Cohesion: 0.19
Nodes (5): find_personal_by_id(), get_personal_by_dni_excluyendo_id(), modificar_personal(), soft_delete_personal(), test_error_de_integridad_revierte_la_baja()

## Knowledge Gaps
- **16 isolated node(s):** `web`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Guía de Demostración para Evaluación`, `Diagrama/Recurso: modelo conceptual v3.jpg` (+11 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 871 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **37 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `roles_required()` connect `roles_required` to `menu_types`, `validar_filtros_autorizacion`, `_responder_resumen`, `entregas.py`, `cupos/validators.py`, `listar_pedidos_autorizacion`, `client`, `auth/services.py`, `obtener_configuracion`, `modificar_pedido`, `crear_pedido`, `delete_pedido`, `authorizations/services.py`, `resumenes/services.py`, `me`, `autenticar_peticion_api`, `modificar_cupo`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `BaseModel` (e.g. with `seed_database()` and `app()`) actually correct?**
  _`BaseModel` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `web`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)` to the rest of the system?**
  _16 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `database.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07387387387387387 - nodes in this community are weakly interconnected._
- **Why does `TipoMenu` connect `TipoMenu` to `database.py`, `evaluar_retiro`, `obtener_tipo_menu`, `personal/services.py`, `test_pedidos_api.py`, `test_tipos_menu_controller.py`, `Sector`, `catalogos/services.py`, `obtener_listado_tipos_menu`, `tipos_menu/services.py`, `crear_tipo_menu`, `pytest`, `pedidos/queries.py`, `test_personal_import_web.py`?**
  _High betweenness centrality (0.037) - this node is a cross-community bridge._
- **Are the 29 inferred relationships involving `Sector` (e.g. with `listar_personal()` and `_catalogos_para_importacion()`) actually correct?**
  _`Sector` has 29 INFERRED edges - model-reasoned connections that need verification._
- **Should `validar_filtros_autorizacion` be split into smaller, more focused modules?**
  _Cohesion score 0.0967741935483871 - nodes in this community are weakly interconnected._