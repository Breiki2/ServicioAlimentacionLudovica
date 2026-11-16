# Graph Report - Proyecto_Ludovica  (2026-11-16)

## Corpus Check
- 225 files · ~112,531 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 9, .css 2, .ini 1)

## Summary
- 2306 nodes · 4566 edges · 150 communities (94 shown, 56 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 275 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6be7872b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- database.py
- validar_filtros_autorizacion
- catalogos/services.py
- test_entregas_api.py
- test_pedidos_api.py
- pytest
- controllers/auth.py
- modificar_cupo
- users/services.py
- test_cupos_api.py
- roles_required
- test_seed_sql_pgadmin.py
- exportaciones.py
- obtener_listado_cupos
- test_users_controller.py
- test_resumenes_api.py
- admin_required
- error.py
- test_comidas_autorizadas_api.py
- test_sectores_jefes_web.py
- web/__init__.py
- test_sectores_jefes.py
- BaseModel
- autorizar_pedido
- _persona
- test_mantenimiento.py
- **Ampliaciones de la API**
- CuposView.vue
- _cliente_autenticado
- test_personal_import_web.py
- test_configuracion.py
- modificar_cupo
- main.ts
- parametrize
- _login
- modificar_pedido
- Componentes
- controllers/sectores.py
- controllers/configuracion.py
- test_api_seguridad.py
- conftest.py
- obtener_pedidos
- ref_reka_ui
- obtener_resumen_comidas
- ref_vue
- test_seed_sql_pgadmin.py
- db
- test_sectores_activo.py
- _rechazar
- components.json
- ResidentesView.vue
- delete_pedido
- validar_tipo_menu
- test_personal_import.py
- **Etapa 2**
- ProgramacionPedido
- obtener_sector_activo_de_jefe
- http.ts
- _rutas_api
- tipos_menu/validators.py
- me
- personal/services.py
- layout.js
- evaluar_retiro
- auth.ts
- obtener_tipo_menu
- AppLayout.vue
- crear_pedido
- pedidosService.ts
- entregas/services.py
- TipoComida
- generar
- Estado del portal (Etapa 2) — 10/11/2026
- **Módulo de Entrega de pedidos**
- test_configuracion_api.py
- test_configuracion_controller.py
- portal
- tsconfig.app.json
- admin_required
- AutorizacionView.vue
- Enunciado segunda entrega app publica.md
- router/index.ts
- **Módulo de Carga de Pedidos**
- SelectContent.vue
- **Módulo de Autorización**
- **Reportes y Estadísticas**
- test_error_de_integridad_revierte_la_baja
- TokenRevocado
- config.ts
- **Login y manejo de sesión**
- actualizar_configuracion
- decorators.py
- configuracion/__init__.py
- client
- tsconfig.json
- **Arquitectura de la aplicación frontend**
- **Layout y navegación**
- _obtener_comidas_y_cupos
- evaluar_retiro
- api-resident-lunches.md
- estado_mantenimiento
- test_crear_tipo_menu_duplicado_inactivo_informa_estado
- AGENTS.md: Reglas del Proyecto Ludovica y Rúbrica CRI-01..39
- test_crear_y_modificar_tipo_menu
- entregas/services.py
- generar_fechas
- Button.vue
- Diagrama/Recurso: favicon.webp
- Diagrama/Recurso: hospital 2.jpg
- Diagrama/Recurso: hospital 3.jpg
- Diagrama/Recurso: hospital_fondo.jpg
- Diagrama/Recurso: hospital.jpg
- CLAUDE.md: Reglas de Trabajo y Entorno de Pruebas
- web
- Root README: Sistema de Gestión Hospital Sor María Ludovica
- env.d.ts
- Input.vue
- test_roles_no_administradores_responden_403
- **Modo mantenimiento y configuración**
- _obtener_estado_confirmado
- _obtener_personal_valido
- resumenes/services.py
- Label.vue
- api-exportaciones-autorizacion.md
- autenticar_peticion_api
- serializar_sector
- test_admin_solo_inicia_sesion_por_html
- test_token_sin_expiracion_es_rechazado
- test_catalogos_devuelven_datos_completos
- test_logout_revoca_token_en_base
- test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt
- test_sesion_adulterada_no_cambia_identidad_del_token
- test_me_incluye_sector_del_jefe
- test_jefe_no_puede_consultar_catalogo_de_sectores
- test_personal_del_jefe_se_limita_en_backend
- test_jefe_crea_en_su_sector_y_no_crea_residentes
- test_error_http_no_previsto_tambien_es_json
- test_produccion_requiere_secreto_de_entorno
- test_baja_sin_sesion_responde_401_antes_de_buscar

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
10. `TipoComida` - 24 edges

## Surprising Connections (you probably didn't know these)
- `_autenticar()` --uses--> `User`  [INFERRED]
  admin/src/core/auth/services.py → admin/src/core/models/user.py
- `autenticar_api()` --uses--> `User`  [INFERRED]
  admin/src/core/auth/services.py → admin/src/core/models/user.py
- `autenticar_admin()` --uses--> `User`  [INFERRED]
  admin/src/core/auth/services.py → admin/src/core/models/user.py
- `password_hash_api()` --calls--> `hash_password()`  [INFERRED]
  admin/tests/conftest.py → admin/src/core/auth/services.py
- `generar_token_api()` --uses--> `User`  [INFERRED]
  admin/src/core/auth/services.py → admin/src/core/models/user.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Interfaz Privada de Administración en Flask/Jinja** — admin_src_web_templates_layout_layout, admin_src_web_templates_users_index_index, admin_src_web_templates_sectores_index_index, admin_src_web_templates_personal_index_index [INFERRED 0.85]

## Communities (150 total, 56 thin omitted)

### Community 0 - "database.py"
Cohesion: 0.06
Nodes (11): obtener_elementos_por_pagina(), TimestampMixin, Configuracion, TipoOperacion, listar_sectores(), obtener_listado_sectores(), listar_tipos_menu(), obtener_listado_tipos_menu() (+3 more)

### Community 1 - "validar_filtros_autorizacion"
Cohesion: 0.11
Nodes (10): _validar_fecha(), validar_filtros_autorizacion(), _validar_id(), validar_fecha_comidas_persona(), validar_filtros_comidas_autorizadas(), _es_id(), validar_entrega(), validar_filtros_entregas() (+2 more)

### Community 2 - "catalogos/services.py"
Cohesion: 0.12
Nodes (7): listar_tipos_menu(), obtener_tipos_comida(), obtener_tipos_menu(), obtener_tipos_personal(), meal_types(), menu_types(), personnel_types()

### Community 3 - "test_entregas_api.py"
Cohesion: 0.06
Nodes (29): _cantidad_entregas(), _cuerpo(), _entrega_de(), _post(), test_autentica_antes_de_validar(), test_cuerpo_invalido(), test_detalle_entrega_devuelve_la_estructura_del_registro(), test_detalle_entrega_inexistente_responde_404() (+21 more)

### Community 4 - "test_pedidos_api.py"
Cohesion: 0.05
Nodes (26): _crear_pedido_con_compromisos(), _payload(), pedido_editable(), _solicitudes_activas(), test_cuenta_una_vez_autorizaciones_y_entregas_distintas(), test_delete_sigue_funcionando_con_bloqueo_de_pedido(), test_endpoint_guarda_estado_regular_y_excepcion_segun_el_cupo(), test_endpoint_rechaza_comidas_repetidas_en_la_lista() (+18 more)

### Community 5 - "pytest"
Cohesion: 0.11
Nodes (7): preparar(), test_exclusiones_y_permisos(), test_generacion_con_pedido_simultaneo_postgresql(), test_generacion_simultanea_postgresql(), enviar(), test_generar_y_repetir_sin_duplicar(), test_sin_sector_residentes_no_crea_pedidos()

### Community 6 - "controllers/auth.py"
Cohesion: 0.06
Nodes (22): AuthError, IncorrectPasswordError, _autenticar(), autenticar_admin(), autenticar_api(), _check_password(), generar_token_api(), revocar_token_api() (+14 more)

### Community 7 - "modificar_cupo"
Cohesion: 0.14
Nodes (6): max_cantidad_autorizada_o_entregada(), obtener_sector(), modificar_cupo(), serializar_cupo(), create_quota(), update_quota()

### Community 8 - "users/services.py"
Cohesion: 0.06
Nodes (20): hash_password(), SoftDeleteMixin, Rol, User, get_jefes_en_otro_sector(), listar_jefes_servicio(), find_rol_by_nombre(), find_user_by_dni() (+12 more)

### Community 9 - "test_cupos_api.py"
Cohesion: 0.07
Nodes (18): _crear_cupo(), datos_cupo(), test_alimentacion_crea_cupo(), test_alimentacion_modifica_cupo(), test_alimentacion_y_comedor_obtienen_detalle(), test_cupo_inexistente_responde_404(), test_datos_invalidos_responden_400(), test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno() (+10 more)

### Community 10 - "roles_required"
Cohesion: 0.05
Nodes (22): validar_filtros_personal(), validar_id_recurso(), validar_filtros_api(), get_authorization_detail(), list_authorizations(), reject_request(), update_authorization(), index() (+14 more)

### Community 11 - "test_seed_sql_pgadmin.py"
Cohesion: 0.14
Nodes (5): Config, DevelopmentConfig, ProductionConfig, TestingConfig, test_logout_sigue_revocado_en_otra_instancia()

### Community 12 - "exportaciones.py"
Cohesion: 0.09
Nodes (13): agrupar_totales(), _celda(), generar_csv(), obtener_totales(), validar_filtros_exportacion(), consultar_comidas_autorizadas(), listar_comidas_autorizadas(), obtener_comidas_autorizadas_persona() (+5 more)

### Community 13 - "obtener_listado_cupos"
Cohesion: 0.20
Nodes (5): listar_cupos(), obtener_cupo_por_id(), obtener_sector_activo_de_jefe(), obtener_cupo_visible(), obtener_listado_cupos()

### Community 14 - "test_users_controller.py"
Cohesion: 0.08
Nodes (16): _login_admin(), _login_jefe(), test_users_create_exitoso(), test_users_create_jefe_servicio_con_sector(), test_users_create_validaciones(), test_users_delete_administrador_rechazado(), test_users_edit_y_update(), test_users_index_filtros_y_orden() (+8 more)

### Community 15 - "test_resumenes_api.py"
Cohesion: 0.08
Nodes (15): test_agrupamiento_con_filtros_y_sin_resultados(), test_agrupamiento_invalido(), test_agrupamientos(), test_alcance_del_jefe(), test_autentica_antes_de_validar(), test_detalle_existente_separa_pedidas_y_autorizadas(), test_excluye_pedidos_eliminados(), test_filtros_invalidos() (+7 more)

### Community 16 - "admin_required"
Cohesion: 0.08
Nodes (21): confirm_delete(), create(), delete(), edit(), _form_data(), _get_tipo_menu_or_404(), index(), new() (+13 more)

### Community 17 - "error.py"
Cohesion: 0.13
Nodes (12): bad_request(), _build_response(), conflict(), forbidden(), http_exception(), HTTPError, internal_server_error(), method_not_allowed() (+4 more)

### Community 18 - "test_comidas_autorizadas_api.py"
Cohesion: 0.08
Nodes (17): _filas_csv(), _get(), test_alimentacion_tambien_consulta(), test_autentica_antes_de_validar(), test_csv_neutraliza_formulas_en_datos_de_personas(), test_exportacion_exige_rango_formato_y_rol(), test_exportaciones_csv_filtran_y_no_paginar(), test_filtros_combinables() (+9 more)

### Community 19 - "test_sectores_jefes_web.py"
Cohesion: 0.05
Nodes (28): get_configuracion(), _id_positivo(), _texto(), validar_alta_usuario(), validar_modificacion_usuario(), _guardar(), _sesion(), test_administrador_guarda_el_mensaje() (+20 more)

### Community 20 - "web/__init__.py"
Cohesion: 0.09
Nodes (10): ensure_created(), init_app(), reset_db(), register_api_blueprints(), register_blueprints(), create_app(), reset_db(), seed_db() (+2 more)

### Community 21 - "test_sectores_jefes.py"
Cohesion: 0.16
Nodes (12): _asignar(), _crear_sector(), _crear_usuarios(), test_asigna_un_jefe_sin_sector_a_sector_activo(), test_asigna_varios_jefes_al_mismo_sector(), test_reactivar_y_asignar_en_el_mismo_envio(), test_rechaza_jefe_activo_en_sector_inactivo(), test_rechaza_jefe_asociado_a_otro_sector() (+4 more)

### Community 22 - "BaseModel"
Cohesion: 0.05
Nodes (33): BaseModel, Autorizacion, Cupo, Entrega, Estado, Pedido, Permiso, Personal (+25 more)

### Community 23 - "autorizar_pedido"
Cohesion: 0.07
Nodes (18): _condiciones_pedidos_autorizacion(), listar_fechas_con_pedidos(), listar_pedidos_para_autorizacion(), listar_solicitudes_activas(), obtener_datos_generales_pedido(), obtener_detalle_para_autorizacion(), obtener_estado_por_nombre(), obtener_pedido_activo() (+10 more)

### Community 24 - "_persona"
Cohesion: 0.08
Nodes (16): _get_or_create(), seed_database(), caso(), ensure(), persona(), test_seed_crea_desayuno_de_quirofano_hoy_autorizado_y_entregado(), _login(), _pedido() (+8 more)

### Community 25 - "test_mantenimiento.py"
Cohesion: 0.10
Nodes (13): _activar(), client(), _guardar_desde_settings(), _sesion(), test_activar_bloquea_la_api_con_el_mensaje(), test_activar_sin_mensaje_muestra_error_y_no_bloquea(), test_desactivar_restablece_el_funcionamiento(), test_el_administrador_sigue_operando_en_mantenimiento() (+5 more)

### Community 26 - "**Ampliaciones de la API**"
Cohesion: 0.11
Nodes (19): **Ampliaciones de la API**, **Autenticación**, **Autorización de pedidos**, **Cupos por sector**, **Entregas**, **Exportaciones**, `GET /api/authorized-meals y GET /api/summaries/* — exportación a CSV.`, `GET /api/configuration — consultar parámetros generales necesarios para las interfaces.` (+11 more)

### Community 27 - "CuposView.vue"
Cohesion: 0.06
Nodes (33): crearCupo(), listarCupos(), modificarCupo(), validarCupo(), cantidad, cantidadEditada, cargando, cargarCupos() (+25 more)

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
Cohesion: 0.14
Nodes (7): obtener_cupo(), obtener_tipo_comida(), crear_cupo(), _filtro_id(), _id_valido(), validar_cupo(), validar_filtros_api()

### Community 32 - "main.ts"
Cohesion: 0.17
Nodes (9): ETIQUETAS, store, app, auth, config, mensajes, Mensaje, TipoMensaje (+1 more)

### Community 33 - "parametrize"
Cohesion: 0.13
Nodes (7): test_cabecera_invalida_responde_401(), test_claims_invalidos_no_producen_500(), test_id_fuera_de_rango_no_llega_a_base(), test_login_operativo_permite_usar_token_sin_cookie(), test_login_rechaza_cuerpos_invalidos_sin_excepciones(), test_personal_rechaza_filtros_invalidos(), test_token_no_habilita_usuario_retirado()

### Community 34 - "_login"
Cohesion: 0.19
Nodes (5): _login(), test_alta_tipo_menu_flujo(), test_edicion_tipo_menu_flujo(), test_listado_tipos_menu_y_filtros(), test_retiro_tipo_menu_sin_y_con_asociaciones()

### Community 35 - "modificar_pedido"
Cohesion: 0.18
Nodes (5): obtener_solicitudes_del_periodo(), _fecha_de_registro(), modificar_pedido(), _obtener_regulares_y_validar_duplicados(), update_pedido()

### Community 36 - "Componentes"
Cohesion: 0.05
Nodes (37): Botón fantasma (contorno sobre oscuro), Botón principal relleno (Menta), Botón principal sobre fondo claro (Verde Ludovica), Cifra destacada (resumen), Componentes, Continuidad con la administración, Contrastes verificados (WCAG 2.1), Elevación (+29 more)

### Community 37 - "controllers/sectores.py"
Cohesion: 0.12
Nodes (13): confirm_delete(), create(), delete(), edit(), _form_data(), _get_sector_or_404(), index(), new() (+5 more)

### Community 38 - "controllers/configuracion.py"
Cohesion: 0.17
Nodes (6): _configuracion_a_form(), edit(), _form_data(), _render_form(), update(), Template Jinja: configuracion/form.html

### Community 39 - "test_api_seguridad.py"
Cohesion: 0.17
Nodes (5): test_alimentacion_crea_residente_y_comedor_no_modifica(), test_api_sectores_es_json_y_conserva_inactivos(), test_jefe_no_modifica_ajenos_residentes_ni_traslada(), test_preflight_cors_no_ejecuta_operacion_ni_exige_token(), test_token_con_firma_ajena_es_rechazado()

### Community 40 - "conftest.py"
Cohesion: 0.24
Nodes (4): app(), bearer_headers(), headers(), password_hash_api()

### Community 41 - "obtener_pedidos"
Cohesion: 0.22
Nodes (4): obtener_pedidos(), validar_filtros_pedidos(), get_pedido(), get_pedidos()

### Community 42 - "ref_reka_ui"
Cohesion: 0.09
Nodes (21): emits, forwarded, props, delegatedProps, props, delegatedProps, forwardedProps, props (+13 more)

### Community 43 - "obtener_resumen_comidas"
Cohesion: 0.18
Nodes (6): _comparar_cantidades(), obtener_resumen_comidas(), _responder_resumen(), resumen_autorizaciones(), resumen_entregas(), resumen_pedidos()

### Community 44 - "ref_vue"
Cohesion: 0.14
Nodes (11): props, props, props, props, props, delegatedProps, props, props (+3 more)

### Community 45 - "test_seed_sql_pgadmin.py"
Cohesion: 0.11
Nodes (11): _filas(), app_sql(), carga_sql(), cargar(), _ejecutar(), test_sql_conserva_seed_python_preexistente(), test_sql_error_revierte_toda_la_carga(), test_sql_fechas_relativas_en_limites_de_calendario() (+3 more)

### Community 46 - "db"
Cohesion: 0.15
Nodes (12): environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+4 more)

### Community 47 - "test_sectores_activo.py"
Cohesion: 0.06
Nodes (16): get_sector_by_nombre(), get_users_by_ids(), crear_sector(), _hay_jefes_nuevos(), modificar_sector(), _validar_jefes(), _entero_positivo(), validar_filtros_listado() (+8 more)

### Community 48 - "_rechazar"
Cohesion: 0.18
Nodes (4): solicitudes_residentes_en_otros_sectores(), _ErrorPedido, _rechazar(), _validar_residentes_entre_sectores()

### Community 49 - "components.json"
Cohesion: 0.09
Nodes (22): aliases, components, composables, lib, ui, utils, font, iconLibrary (+14 more)

### Community 50 - "ResidentesView.vue"
Cohesion: 0.09
Nodes (23): generarAlmuerzosResidentes(), listarPersonal(), listarTiposPersonal(), validarPeriodo(), cargando, cargarResidentes(), confirmar(), desde (+15 more)

### Community 51 - "delete_pedido"
Cohesion: 0.15
Nodes (6): obtener_pedido_por_id(), obtener_solicitudes_por_pedido(), pedido_tiene_historial(), delete_pedido(), _reemplazar_solicitudes(), soft_delete_pedido()

### Community 52 - "validar_tipo_menu"
Cohesion: 0.12
Nodes (9): get_tipo_menu_by_nombre(), crear_tipo_menu(), modificar_tipo_menu(), validar_tipo_menu(), test_validar_tipo_menu_datos_validos(), test_validar_tipo_menu_estado_invalido(), test_validar_tipo_menu_inactivo(), test_validar_tipo_menu_nombre_demasiado_largo() (+1 more)

### Community 53 - "test_personal_import.py"
Cohesion: 0.26
Nodes (5): _archivo_csv(), _crear_catalogos(), test_importacion_completa_exitosa(), test_importacion_descarta_sector_de_residente(), test_importacion_parcial_reporta_cada_rechazo()

### Community 54 - "**Etapa 2**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Diseño responsive y accesibilidad**, **Etapa 2**, **Manejo de errores y validaciones**, **Requerimientos funcionales**, **Requerimientos funcionales**

### Community 55 - "ProgramacionPedido"
Cohesion: 0.25
Nodes (4): CreationTimestampMixin, Operacion, ProgramacionPedido, _persistir_programacion()

### Community 56 - "obtener_sector_activo_de_jefe"
Cohesion: 0.25
Nodes (4): obtener_pedido_detalle(), obtener_sector_activo_de_jefe(), obtener_detalle_pedido(), _obtener_sector()

### Community 57 - "http.ts"
Cohesion: 0.10
Nodes (7): ApiError, configurarHttp(), http, Manejadores, Parametros, Parametros, TipoResumen

### Community 58 - "_rutas_api"
Cohesion: 0.25
Nodes (4): _rutas_api(), test_api_siempre_responde_json_y_no_expone_formularios(), test_cookie_administrativa_no_autentica_la_api(), test_toda_la_api_exige_bearer_antes_de_procesar_datos()

### Community 59 - "tipos_menu/validators.py"
Cohesion: 0.25
Nodes (3): _entero_positivo(), validar_filtros_listado(), test_validar_filtros_listado()

### Community 61 - "personal/services.py"
Cohesion: 0.04
Nodes (35): listar_tipos_personal(), find_personal_by_id(), get_personal_by_dni_excluyendo_id(), _agregar_rechazo(), _catalogos_para_importacion(), crear_personal(), crear_personal_operativo(), ImportacionCsvError (+27 more)

### Community 62 - "layout.js"
Cohesion: 0.31
Nodes (4): guardarPreferencia(), isSidebarHidden(), setSidebarHidden(), syncDesktopToggle()

### Community 63 - "evaluar_retiro"
Cohesion: 0.22
Nodes (5): contar_personal_asociado(), contar_solicitudes_asociadas(), tiene_asociaciones(), evaluar_retiro(), retirar_tipo_menu()

### Community 64 - "auth.ts"
Cohesion: 0.22
Nodes (8): auth, router, login(), logout(), RespuestaLogin, guardarToken(), leerToken(), useAuthStore

### Community 66 - "AppLayout.vue"
Cohesion: 0.16
Nodes (14): Rol, ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION, ROLES_OPERATIVOS, RUTA_INICIAL, auth, OPCIONES (+6 more)

### Community 67 - "crear_pedido"
Cohesion: 0.29
Nodes (3): crear_pedido(), _respuesta_error(), create_pedido()

### Community 69 - "entregas/services.py"
Cohesion: 0.10
Nodes (9): obtener_detalle_entrega(), obtener_resumen_entregas(), registrar_entrega(), _serializar_entrega_registro(), _serializar_persona(), create_entrega(), get_entrega(), get_resumen_entregas() (+1 more)

### Community 70 - "TipoComida"
Cohesion: 0.18
Nodes (4): listar_tipos_comida(), TipoComida, test_seed_crea_cupo_por_sector_activo_y_comida_sin_duplicar(), test_catalogo_comidas_y_permisos()

### Community 71 - "generar"
Cohesion: 0.07
Nodes (15): validar_datos_pedido(), _validar_fecha_iso(), _validar_id_persona(), _validar_personas(), validar_reemplazo_pedido(), catalogos(), pedidos_sector(), residentes_activos() (+7 more)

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

### Community 78 - "admin_required"
Cohesion: 0.10
Nodes (15): listar_roles(), listar_sectores_activos(), logout(), create(), delete(), edit(), _form_data(), index() (+7 more)

### Community 79 - "AutorizacionView.vue"
Cohesion: 0.07
Nodes (24): exportarAutorizaciones(), listarSectores(), listarTiposComida(), listarTiposMenu(), Parametros, cargando, cargarCatalogos(), catalogosError (+16 more)

### Community 80 - "Enunciado segunda entrega app publica.md"
Cohesion: 0.50
Nodes (3): 1 Requisitos técnicos, Aclaraciones del 2/11, **Requisitos técnicos y pautas de trabajo**

### Community 82 - "**Módulo de Carga de Pedidos**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Módulo de Carga de Pedidos**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 83 - "SelectContent.vue"
Cohesion: 0.29
Nodes (4): delegatedProps, emits, forwarded, props

### Community 84 - "**Módulo de Autorización**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Módulo de Autorización**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 85 - "**Reportes y Estadísticas**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Notas**, **Permisos**, **Reportes y Estadísticas**, **Requerimientos funcionales**

### Community 89 - "config.ts"
Cohesion: 0.29
Nodes (6): Configuracion, obtenerConfiguracion(), useConfigStore, config, route, router

### Community 90 - "**Login y manejo de sesión**"
Cohesion: 0.40
Nodes (5): **Descripción**, **Login y manejo de sesión**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 91 - "actualizar_configuracion"
Cohesion: 0.33
Nodes (3): actualizar_configuracion(), test_mantenimiento_exige_token_antes_del_bloqueo(), test_paginacion_configurada_se_aplica_a_consultas_api()

### Community 95 - "configuracion/__init__.py"
Cohesion: 0.20
Nodes (4): _configuracion_por_defecto(), obtener_configuracion(), serializar_configuracion(), show()

### Community 97 - "tsconfig.json"
Cohesion: 0.40
Nodes (4): compilerOptions, paths, files, references

### Community 98 - "**Arquitectura de la aplicación frontend**"
Cohesion: 0.50
Nodes (4): **Arquitectura de la aplicación frontend**, **Descripción**, **Notas**, **Requerimientos funcionales**

### Community 99 - "**Layout y navegación**"
Cohesion: 0.50
Nodes (4): **Descripción**, **Layout y navegación**, **Notas**, **Requerimientos funcionales**

### Community 100 - "_obtener_comidas_y_cupos"
Cohesion: 0.33
Nodes (3): bloquear_cupos(), obtener_comidas_por_nombre(), _obtener_comidas_y_cupos()

### Community 101 - "evaluar_retiro"
Cohesion: 0.25
Nodes (4): tiene_asociaciones(), tiene_jefes_activos(), evaluar_retiro(), retirar_sector()

### Community 103 - "estado_mantenimiento"
Cohesion: 0.40
Nodes (3): estado_mantenimiento(), es_ruta_bloqueable(), bloquear_api_en_mantenimiento()

### Community 108 - "entregas/services.py"
Cohesion: 0.10
Nodes (7): bloquear_solicitudes_autorizadas(), _condiciones_comidas_autorizadas(), consultar_resumen_entregas(), listar_entregas(), obtener_entrega(), listar_entregas(), serializar_entrega()

### Community 125 - "Input.vue"
Cohesion: 0.40
Nodes (3): emits, modelValue, props

### Community 127 - "**Modo mantenimiento y configuración**"
Cohesion: 0.50
Nodes (4): **Descripción**, **Modo mantenimiento y configuración**, **Notas**, **Requerimientos funcionales**

### Community 134 - "autenticar_peticion_api"
Cohesion: 0.18
Nodes (7): verificar_token_api(), autenticar_peticion_api(), decorate(), token_required(), wrapped(), register_hooks(), check_web_authentication()

## Knowledge Gaps
- **13 isolated node(s):** `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Diagrama/Recurso: favicon.webp` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1222 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **56 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `admin_required()` connect `admin_required` to `controllers/sectores.py`, `controllers/configuracion.py`, `controllers/auth.py`, `roles_required`, `admin_required`, `decorators.py`, `me`, `personal/services.py`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `BaseModel` (e.g. with `seed_database()` and `app()`) actually correct?**
  _`BaseModel` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `database.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05667485667485667 - nodes in this community are weakly interconnected._
- **Why does `Sector` connect `BaseModel` to `database.py`, `test_pedidos_api.py`, `pytest`, `controllers/auth.py`, `TipoComida`, `users/services.py`, `test_cupos_api.py`, `test_seed_sql_pgadmin.py`, `admin_required`, `test_sectores_activo.py`, `test_personal_import_web.py`, `test_sectores_jefes_web.py`, `test_personal_import.py`, `test_sectores_jefes.py`, `_persona`, `personal/services.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 33 inferred relationships involving `Sector` (e.g. with `listar_personal()` and `_catalogos_para_importacion()`) actually correct?**
  _`Sector` has 33 INFERRED edges - model-reasoned connections that need verification._
- **Should `validar_filtros_autorizacion` be split into smaller, more focused modules?**
  _Cohesion score 0.10846560846560846 - nodes in this community are weakly interconnected._