# Graph Report - code  (2026-10-26)

## Corpus Check
- 144 files · ~79,158 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 6 file(s) not represented in the graph (top: (none) 4, .csv 1, .css 1)

## Summary
- 1734 nodes · 3651 edges · 120 communities (71 shown, 49 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 245 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f5bb370e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- database.py
- validar_filtros_autorizacion
- Sector
- test_entregas_api.py
- test_pedidos_api.py
- authorizations/services.py
- auth/services.py
- roles_required
- modificar_user
- test_cupos_api.py
- constants.py
- admin_required
- personal/services.py
- personal_admin.py
- test_users_controller.py
- test_resumenes_api.py
- listar_tipos_menu
- error.py
- test_comidas_autorizadas_api.py
- test_sectores_jefes_web.py
- create_app
- test_sectores_jefes.py
- users/services.py
- autorizar_pedido
- pedidos/services.py
- test_mantenimiento.py
- web/__init__.py
- serializar_usuario_api
- _cliente_autenticado
- test_personal_import_web.py
- Configuracion
- modificar_cupo
- controllers/configuracion.py
- _responder_resumen
- test_tipos_menu_controller.py
- obtener_comidas_autorizadas_persona
- tipos_menu.py
- controllers/sectores.py
- parametrize
- datos
- seed_database
- test_api_seguridad.py
- token_revocado.py
- obtener_listado_cupos
- _obtener_regulares_y_validar_duplicados
- _filas
- db
- catalogos/services.py
- crear_pedido
- pedidos/validators.py
- test_sectores_activo.py
- update
- validar_tipo_menu
- pytest
- evaluar_retiro
- conftest.py
- resumenes/services.py
- sectores/validators.py
- users/validators.py
- tipos_menu/validators.py
- autenticar_peticion_api
- _render_form
- layout.js
- mantenimiento.py
- _obtener_personal_valido
- entregas/services.py
- evaluar_retiro
- _get_tipo_menu_or_404
- _rutas_api
- get_resumen_entregas
- test_mantenimiento_exige_token_antes_del_bloqueo
- _obtener_comidas_y_cupos
- Config
- app_sql
- test_configuracion_api.py
- test_configuracion_controller.py
- registrar_entrega
- _rechazar
- decorators.py
- delete
- generar_token_api
- generar_fechas
- me
- _obtener_estado_confirmado
- modificar_pedido
- get_sector_by_id
- test_error_de_integridad_revierte_la_baja
- client
- listar_sectores
- test_crear_tipo_menu_duplicado_inactivo_informa_estado
- test_crear_y_modificar_tipo_menu
- test_admin_solo_inicia_sesion_por_html
- test_catalogos_devuelven_datos_completos
- test_retiro_sin_asociaciones_elimina_fila
- test_sesion_adulterada_no_cambia_identidad_del_token
- test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt
- test_me_incluye_sector_del_jefe
- test_personal_del_jefe_se_limita_en_backend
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
3. `Sector` - 45 edges
4. `admin_required()` - 42 edges
5. `TipoMenu` - 39 edges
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
- **Modelado de Datos Relacionales: Conceptual, Lógico y Físico** — admin_modelo_conceptual_v3_modelo_conceptual_v3 [EXTRACTED 1.00]
- **Interfaz Privada de Administración en Flask/Jinja** — admin_src_web_templates_layout_layout, admin_src_web_templates_users_index_index, admin_src_web_templates_sectores_index_index, admin_src_web_templates_personal_index_index [INFERRED 0.85]

## Communities (120 total, 49 thin omitted)

### Community 0 - "database.py"
Cohesion: 0.07
Nodes (14): BaseModel, CreationTimestampMixin, SoftDeleteMixin, TimestampMixin, Operacion, Permiso, ProgramacionPedido, Rol (+6 more)

### Community 1 - "validar_filtros_autorizacion"
Cohesion: 0.10
Nodes (10): _validar_fecha(), validar_filtros_autorizacion(), _validar_id(), validar_fecha_comidas_persona(), validar_filtros_comidas_autorizadas(), validar_filtros_resumen_entregas(), validar_filtros_resumen(), get_sector_by_nombre() (+2 more)

### Community 2 - "Sector"
Cohesion: 0.05
Nodes (31): listar_entregas(), obtener_entrega(), Autorizacion, Entrega, Estado, Pedido, Personal, Sector (+23 more)

### Community 3 - "test_entregas_api.py"
Cohesion: 0.06
Nodes (29): _cantidad_entregas(), _cuerpo(), _entrega_de(), _post(), test_autentica_antes_de_validar(), test_cuerpo_invalido(), test_detalle_entrega_devuelve_la_estructura_del_registro(), test_detalle_entrega_inexistente_responde_404() (+21 more)

### Community 4 - "test_pedidos_api.py"
Cohesion: 0.05
Nodes (30): Cupo, _crear_pedido_con_compromisos(), _payload(), pedido_editable(), _preparar_pedido(), _solicitudes_activas(), test_cuenta_una_vez_autorizaciones_y_entregas_distintas(), test_delete_sigue_funcionando_con_bloqueo_de_pedido() (+22 more)

### Community 5 - "authorizations/services.py"
Cohesion: 0.09
Nodes (10): _condiciones_pedidos_autorizacion(), listar_fechas_con_pedidos(), listar_pedidos_para_autorizacion(), obtener_datos_generales_pedido(), obtener_detalle_para_autorizacion(), resumir_solicitudes_por_pedido(), serializar_detalle_autorizacion(), serializar_listado_autorizaciones() (+2 more)

### Community 6 - "auth/services.py"
Cohesion: 0.08
Nodes (16): AuthError, IncorrectPasswordError, _autenticar(), autenticar_admin(), autenticar_api(), _check_password(), validar_credenciales(), AdminCannotUseApiError (+8 more)

### Community 7 - "roles_required"
Cohesion: 0.08
Nodes (11): get_authorization_detail(), list_authorizations(), menu_types(), personnel_types(), show(), index(), show_cupo(), update_quota() (+3 more)

### Community 8 - "modificar_user"
Cohesion: 0.15
Nodes (6): find_user_by_email_excluding(), find_user_by_id(), modificar_user(), soft_delete_user(), toggle_block_user(), update()

### Community 9 - "test_cupos_api.py"
Cohesion: 0.07
Nodes (18): _crear_cupo(), datos_cupo(), test_alimentacion_crea_cupo(), test_alimentacion_modifica_cupo(), test_alimentacion_y_comedor_obtienen_detalle(), test_cupo_inexistente_responde_404(), test_datos_invalidos_responden_400(), test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno() (+10 more)

### Community 10 - "constants.py"
Cohesion: 0.09
Nodes (10): validar_filtros_personal(), validar_id_recurso(), validar_filtros_api(), index(), personnel(), show(), API REST para interfaces operativas de Vue.js con Autenticación Bearer, Gestión de Cupos: Clasificación Automática Regular / Excepción (+2 more)

### Community 11 - "admin_required"
Cohesion: 0.12
Nodes (12): listar_roles(), create(), delete(), edit(), _form_data(), index(), new(), _render_form() (+4 more)

### Community 12 - "personal/services.py"
Cohesion: 0.10
Nodes (14): find_personal_by_id(), get_personal_by_dni_excluyendo_id(), crear_personal(), crear_personal_operativo(), modificar_personal(), obtener_listado_personal(), obtener_personal_sector(), obtener_personal_visible() (+6 more)

### Community 13 - "personal_admin.py"
Cohesion: 0.11
Nodes (14): ImportacionCsvError, create(), delete(), _form_data(), import_file(), update(), Template Jinja: auth/login.html, Template Jinja: auth/me.html (+6 more)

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
Cohesion: 0.07
Nodes (23): get_configuracion(), _guardar(), _sesion(), test_administrador_guarda_el_mensaje(), test_el_mensaje_guardado_se_muestra_en_el_formulario(), test_el_mensaje_se_guarda_sin_espacios_en_los_extremos(), test_formulario_valida_en_cliente_el_mensaje_obligatorio(), test_modificar_un_mensaje_existente() (+15 more)

### Community 20 - "create_app"
Cohesion: 0.11
Nodes (9): ensure_created(), init_app(), reset_db(), register_api_blueprints(), create_app(), reset_db(), seed_db(), _error_conexion_bd() (+1 more)

### Community 21 - "test_sectores_jefes.py"
Cohesion: 0.16
Nodes (12): _asignar(), _crear_sector(), _crear_usuarios(), test_asigna_un_jefe_sin_sector_a_sector_activo(), test_asigna_varios_jefes_al_mismo_sector(), test_reactivar_y_asignar_en_el_mismo_envio(), test_rechaza_jefe_activo_en_sector_inactivo(), test_rechaza_jefe_asociado_a_otro_sector() (+4 more)

### Community 22 - "users/services.py"
Cohesion: 0.08
Nodes (13): hash_password(), obtener_elementos_por_pagina(), obtener_listado_sectores(), obtener_sector_utilizable(), serializar_sector(), obtener_listado_tipos_menu(), EmailAlreadyExistsError, find_rol_by_nombre() (+5 more)

### Community 23 - "autorizar_pedido"
Cohesion: 0.10
Nodes (10): listar_solicitudes_activas(), obtener_estado_por_nombre(), obtener_pedido_activo(), obtener_ultima_autorizacion(), pedido_tiene_autorizaciones_positivas(), autorizar_pedido(), rechazar_pedido(), validar_decisiones_autorizacion() (+2 more)

### Community 24 - "pedidos/services.py"
Cohesion: 0.10
Nodes (5): _persistir_programacion(), _pedido(), test_seed_conserva_ediciones_bajas_y_configuracion(), test_seed_respeta_sector_previo_del_jefe_y_email_sin_mayusculas(), test_baja_sin_sesion_responde_401_antes_de_buscar()

### Community 25 - "test_mantenimiento.py"
Cohesion: 0.10
Nodes (13): _activar(), client(), _guardar_desde_settings(), _sesion(), test_activar_bloquea_la_api_con_el_mensaje(), test_activar_sin_mensaje_muestra_error_y_no_bloquea(), test_desactivar_restablece_el_funcionamiento(), test_el_administrador_sigue_operando_en_mantenimiento() (+5 more)

### Community 27 - "serializar_usuario_api"
Cohesion: 0.11
Nodes (7): serializar_usuario_api(), me(), create_personal_route(), index_personal(), show_personal(), soft_delete_personal_route(), update_personal_route()

### Community 28 - "_cliente_autenticado"
Cohesion: 0.15
Nodes (7): _cliente_autenticado(), test_baja_con_historial_desactiva_sin_ocultar(), test_baja_sin_historial_es_logica(), test_comedor_no_puede_dar_de_baja(), test_jefe_no_puede_retirar_personal_ajeno_ni_residentes(), test_jefe_sin_sector_no_puede_dar_de_baja(), test_persona_inexistente_responde_404()

### Community 29 - "test_personal_import_web.py"
Cohesion: 0.17
Nodes (8): _crear_catalogos(), _csv(), _sesion_admin(), test_api_importacion_requiere_administrador(), test_importacion_administrativa_no_se_expone_en_api(), test_pantalla_html_identifica_personas_no_importadas(), test_pantalla_html_muestra_informe(), test_pantalla_html_muestra_listado_y_alta()

### Community 30 - "Configuracion"
Cohesion: 0.08
Nodes (12): actualizar_configuracion(), _configuracion_por_defecto(), obtener_configuracion(), serializar_configuracion(), _normalizar_modo_mantenimiento(), validar_configuracion(), Configuracion, test_actualizar_configuracion_crea_fila_unica() (+4 more)

### Community 31 - "modificar_cupo"
Cohesion: 0.11
Nodes (10): max_cantidad_autorizada_o_entregada(), obtener_cupo(), obtener_sector(), obtener_tipo_comida(), crear_cupo(), modificar_cupo(), _filtro_id(), _id_valido() (+2 more)

### Community 32 - "controllers/configuracion.py"
Cohesion: 0.17
Nodes (6): _configuracion_a_form(), edit(), _form_data(), _render_form(), update(), Template Jinja: configuracion/form.html

### Community 33 - "_responder_resumen"
Cohesion: 0.28
Nodes (4): _responder_resumen(), resumen_autorizaciones(), resumen_entregas(), resumen_pedidos()

### Community 34 - "test_tipos_menu_controller.py"
Cohesion: 0.18
Nodes (6): _login(), test_acceso_no_autenticado_redirige_a_login(), test_alta_tipo_menu_flujo(), test_edicion_tipo_menu_flujo(), test_listado_tipos_menu_y_filtros(), test_roles_no_administradores_responden_403()

### Community 35 - "obtener_comidas_autorizadas_persona"
Cohesion: 0.15
Nodes (8): bloquear_solicitudes_autorizadas(), _condiciones_comidas_autorizadas(), consultar_comidas_autorizadas(), listar_comidas_autorizadas(), obtener_comidas_autorizadas_persona(), _serializar_comida(), _serializar_persona(), _serializar_totales()

### Community 36 - "tipos_menu.py"
Cohesion: 0.16
Nodes (7): edit(), index(), new(), _render_form(), Template Jinja: tipos_menu/delete.html, Template Jinja: tipos_menu/form.html, Template Jinja: tipos_menu/index.html

### Community 37 - "controllers/sectores.py"
Cohesion: 0.12
Nodes (12): create(), delete(), edit(), _form_data(), _get_sector_or_404(), index(), new(), _render_form() (+4 more)

### Community 38 - "parametrize"
Cohesion: 0.13
Nodes (7): test_cabecera_invalida_responde_401(), test_claims_invalidos_no_producen_500(), test_id_fuera_de_rango_no_llega_a_base(), test_login_operativo_permite_usar_token_sin_cookie(), test_login_rechaza_cuerpos_invalidos_sin_excepciones(), test_personal_rechaza_filtros_invalidos(), test_token_no_habilita_usuario_retirado()

### Community 40 - "seed_database"
Cohesion: 0.10
Nodes (13): _get_or_create(), seed_database(), caso(), ensure(), persona(), test_seed_crea_desayuno_de_quirofano_hoy_autorizado_y_entregado(), _login(), _persona() (+5 more)

### Community 41 - "test_api_seguridad.py"
Cohesion: 0.09
Nodes (10): test_alimentacion_crea_residente_y_comedor_no_modifica(), test_api_sectores_es_json_y_conserva_inactivos(), test_error_http_no_previsto_tambien_es_json(), test_jefe_crea_en_su_sector_y_no_crea_residentes(), test_jefe_no_modifica_ajenos_residentes_ni_traslada(), test_jefe_no_puede_consultar_catalogo_de_sectores(), test_paginacion_configurada_se_aplica_a_consultas_api(), test_preflight_cors_no_ejecuta_operacion_ni_exige_token() (+2 more)

### Community 42 - "token_revocado.py"
Cohesion: 0.18
Nodes (5): token_esta_revocado(), revocar_token_api(), verificar_token_api(), TokenRevocado, test_logout_revoca_token_en_base()

### Community 43 - "obtener_listado_cupos"
Cohesion: 0.13
Nodes (7): listar_cupos(), obtener_cupo_por_id(), obtener_sector_activo_de_jefe(), obtener_cupo_visible(), obtener_listado_cupos(), serializar_cupo(), create_quota()

### Community 44 - "_obtener_regulares_y_validar_duplicados"
Cohesion: 0.29
Nodes (3): obtener_solicitudes_del_periodo(), _fecha_de_registro(), _obtener_regulares_y_validar_duplicados()

### Community 45 - "_filas"
Cohesion: 0.13
Nodes (8): _filas(), test_seed_revierte_altas_si_falla_el_commit(), _ejecutar(), test_sql_conserva_seed_python_preexistente(), test_sql_error_revierte_toda_la_carga(), test_sql_fechas_relativas_en_limites_de_calendario(), test_sql_recorridos_integrales(), test_sql_sin_ids_fijos_y_equivalencia_con_python()

### Community 46 - "db"
Cohesion: 0.15
Nodes (12): environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+4 more)

### Community 47 - "catalogos/services.py"
Cohesion: 0.20
Nodes (3): listar_tipos_menu(), obtener_tipos_menu(), obtener_tipos_personal()

### Community 48 - "crear_pedido"
Cohesion: 0.33
Nodes (3): crear_pedido(), _obtener_sector(), _respuesta_error()

### Community 49 - "pedidos/validators.py"
Cohesion: 0.23
Nodes (5): validar_datos_pedido(), _validar_fecha_iso(), _validar_id_persona(), _validar_personas(), validar_reemplazo_pedido()

### Community 50 - "test_sectores_activo.py"
Cohesion: 0.16
Nodes (5): _crear_jefe(), test_alta_sector_informa_error_en_activo(), test_sector_con_jefe_activo_no_se_desactiva_ni_retira(), test_sector_con_jefe_inactivo_se_desactiva_conservando_asociacion(), test_seed_funciona_con_sector_activo()

### Community 51 - "update"
Cohesion: 0.18
Nodes (6): get_tipo_menu_by_nombre(), crear_tipo_menu(), modificar_tipo_menu(), create(), _form_data(), update()

### Community 52 - "validar_tipo_menu"
Cohesion: 0.17
Nodes (6): validar_tipo_menu(), test_validar_tipo_menu_datos_validos(), test_validar_tipo_menu_estado_invalido(), test_validar_tipo_menu_inactivo(), test_validar_tipo_menu_nombre_demasiado_largo(), test_validar_tipo_menu_nombre_vacio()

### Community 53 - "pytest"
Cohesion: 0.17
Nodes (8): _agregar_rechazo(), importar_personal_csv(), _archivo_csv(), _crear_catalogos(), test_importacion_completa_exitosa(), test_importacion_descarta_sector_de_residente(), test_importacion_parcial_reporta_cada_rechazo(), test_importacion_rechaza_cabecera_invalida()

### Community 54 - "evaluar_retiro"
Cohesion: 0.20
Nodes (5): tiene_asociaciones(), tiene_jefes_activos(), evaluar_retiro(), retirar_sector(), confirm_delete()

### Community 55 - "conftest.py"
Cohesion: 0.21
Nodes (5): app(), bearer_headers(), headers(), password_hash_api(), usuarios_api()

### Community 56 - "resumenes/services.py"
Cohesion: 0.11
Nodes (9): obtener_sector_activo_de_jefe(), obtener_detalle_pedido(), obtener_pedidos(), validar_filtros_pedidos(), consultar_cantidades_comidas(), _comparar_cantidades(), obtener_resumen_comidas(), get_pedido() (+1 more)

### Community 57 - "sectores/validators.py"
Cohesion: 0.10
Nodes (10): get_users_by_ids(), crear_sector(), _hay_jefes_nuevos(), modificar_sector(), _validar_jefes(), _entero_positivo(), validar_filtros_listado(), validar_ids_jefes() (+2 more)

### Community 58 - "users/validators.py"
Cohesion: 0.31
Nodes (4): _id_positivo(), _texto(), validar_alta_usuario(), validar_modificacion_usuario()

### Community 59 - "tipos_menu/validators.py"
Cohesion: 0.25
Nodes (3): _entero_positivo(), validar_filtros_listado(), test_validar_filtros_listado()

### Community 60 - "autenticar_peticion_api"
Cohesion: 0.22
Nodes (6): autenticar_peticion_api(), decorate(), token_required(), wrapped(), register_hooks(), check_web_authentication()

### Community 61 - "_render_form"
Cohesion: 0.14
Nodes (8): listar_tipos_personal(), listar_sectores_activos(), edit(), import_page(), index(), new(), _personal_form(), _render_form()

### Community 62 - "layout.js"
Cohesion: 0.31
Nodes (4): guardarPreferencia(), isSidebarHidden(), setSidebarHidden(), syncDesktopToggle()

### Community 63 - "mantenimiento.py"
Cohesion: 0.29
Nodes (3): estado_mantenimiento(), es_ruta_bloqueable(), bloquear_api_en_mantenimiento()

### Community 65 - "entregas/services.py"
Cohesion: 0.16
Nodes (5): consultar_resumen_entregas(), listar_entregas(), serializar_entrega(), _serializar_entrega_registro(), _serializar_persona()

### Community 66 - "evaluar_retiro"
Cohesion: 0.29
Nodes (4): contar_personal_asociado(), contar_solicitudes_asociadas(), tiene_asociaciones(), evaluar_retiro()

### Community 67 - "_get_tipo_menu_or_404"
Cohesion: 0.25
Nodes (4): get_tipo_menu_by_id(), obtener_tipo_menu(), confirm_delete(), _get_tipo_menu_or_404()

### Community 68 - "_rutas_api"
Cohesion: 0.25
Nodes (4): _rutas_api(), test_api_siempre_responde_json_y_no_expone_formularios(), test_cookie_administrativa_no_autentica_la_api(), test_toda_la_api_exige_bearer_antes_de_procesar_datos()

### Community 69 - "get_resumen_entregas"
Cohesion: 0.15
Nodes (6): obtener_detalle_entrega(), obtener_resumen_entregas(), validar_filtros_entregas(), get_entrega(), get_resumen_entregas(), list_entregas()

### Community 71 - "_obtener_comidas_y_cupos"
Cohesion: 0.33
Nodes (3): bloquear_cupos(), obtener_comidas_por_nombre(), _obtener_comidas_y_cupos()

### Community 72 - "Config"
Cohesion: 0.20
Nodes (5): Config, DevelopmentConfig, ProductionConfig, TestingConfig, test_produccion_requiere_secreto_de_entorno()

### Community 73 - "app_sql"
Cohesion: 0.33
Nodes (3): app_sql(), carga_sql(), cargar()

### Community 76 - "registrar_entrega"
Cohesion: 0.22
Nodes (4): registrar_entrega(), _es_id(), validar_entrega(), create_entrega()

### Community 84 - "modificar_pedido"
Cohesion: 0.15
Nodes (7): obtener_pedido_por_id(), obtener_solicitudes_por_pedido(), pedido_tiene_historial(), delete_pedido(), modificar_pedido(), _reemplazar_solicitudes(), soft_delete_pedido()

## Knowledge Gaps
- **16 isolated node(s):** `web`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Guía de Demostración para Evaluación`, `Diagrama/Recurso: modelo conceptual v3.jpg`, `Diagrama/Recurso: modelo físico v3.jpg` (+11 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 867 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `roles_required()` connect `roles_required` to `validar_filtros_autorizacion`, `_responder_resumen`, `get_resumen_entregas`, `auth/services.py`, `constants.py`, `obtener_listado_cupos`, `registrar_entrega`, `modificar_pedido`, `autorizar_pedido`, `resumenes/services.py`, `test_mantenimiento.py`, `serializar_usuario_api`, `autenticar_peticion_api`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `BaseModel` (e.g. with `seed_database()` and `app()`) actually correct?**
  _`BaseModel` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `web`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Guía de Demostración para Evaluación` to the rest of the system?**
  _16 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `database.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06925624811803674 - nodes in this community are weakly interconnected._
- **Why does `TipoMenu` connect `Sector` to `database.py`, `test_retiro_sin_asociaciones_elimina_fila`, `evaluar_retiro`, `_get_tipo_menu_or_404`, `test_pedidos_api.py`, `test_tipos_menu_controller.py`, `catalogos/services.py`, `listar_tipos_menu`, `delete`, `update`, `pytest`, `users/services.py`, `pedidos/services.py`, `test_personal_import_web.py`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 28 inferred relationships involving `Sector` (e.g. with `listar_personal()` and `get_jefes_en_otro_sector()`) actually correct?**
  _`Sector` has 28 INFERRED edges - model-reasoned connections that need verification._
- **Should `validar_filtros_autorizacion` be split into smaller, more focused modules?**
  _Cohesion score 0.10344827586206896 - nodes in this community are weakly interconnected._