# Graph Report - code  (2026-11-16)

## Corpus Check
- 225 files · ~103,859 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 10, .css 2, .example 1)

## Summary
- 2316 nodes · 4581 edges · 142 communities (92 shown, 50 thin omitted)
- Extraction: 94% EXTRACTED · 6% INFERRED · 0% AMBIGUOUS · INFERRED: 277 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fa4880a3`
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
- sectores/queries.py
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
- Sector
- autorizar_pedido
- test_seed_integral.py
- _sesion
- **Ampliaciones de la API**
- authorizations/services.py
- test_personal_baja.py
- test_personal_import_web.py
- test_configuracion.py
- users/services.py
- pytest
- _responder_resumen
- test_tipos_menu_controller.py
- crear_pedido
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
- _solicitudes_activas
- pedidos/validators.py
- test_sectores_activo.py
- _reemplazar_solicitudes
- validar_tipo_menu
- listar_pedidos_autorizacion
- **Etapa 2**
- serializar_usuario_api
- personal/queries.py
- _rutas_api
- users/validators.py
- tipos_menu/validators.py
- web/__init__.py
- personal/services.py
- layout.js
- users/validators.py
- evaluar_retiro
- _obtener_regulares_y_validar_duplicados
- router/index.ts
- roles_required
- validar_filtros_api
- listar_entregas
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
- _obtener_comidas_y_cupos
- **Módulo de Carga de Pedidos**
- modificar_pedido
- **Módulo de Autorización**
- **Reportes y Estadísticas**
- app_sql
- **Autorización de pedidos**
- _ErrorPedido
- **Login y manejo de sesión**
- **Pedidos de comidas**
- login_required
- generar_fechas
- **Pedidos de comidas**
- tsconfig.json
- **Arquitectura de la aplicación frontend**
- **Layout y navegación**
- bloquear_solicitudes_autorizadas
- _serializar_entrega_registro
- listar_entregas
- register_mantenimiento
- test_crear_tipo_menu_duplicado_inactivo_informa_estado
- AGENTS.md: Reglas del Proyecto Ludovica y Rúbrica CRI-01..39
- test_crear_y_modificar_tipo_menu
- authorizations/services.py
- _obtener_estado_confirmado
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
- _validar_residentes_entre_sectores
- _rechazar
- listar_entregas
- test_paginacion_configurada_se_aplica_a_consultas_api
- test_mantenimiento_exige_token_antes_del_bloqueo
- decorate
- obtener_entrega
- test_admin_solo_inicia_sesion_por_html
- test_sesion_adulterada_no_cambia_identidad_del_token
- test_me_incluye_sector_del_jefe
- test_jefe_crea_en_su_sector_y_no_crea_residentes
- test_error_http_no_previsto_tambien_es_json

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
- `pedido()` --calls--> `Pedido`  [INFERRED]
  admin/tests/web/test_entregas_api.py → admin/src/core/models/pedido.py
- `password_hash_api()` --calls--> `hash_password()`  [INFERRED]
  admin/tests/conftest.py → admin/src/core/auth/services.py
- `headers()` --calls--> `generar_token_api()`  [INFERRED]
  admin/tests/conftest.py → admin/src/core/auth/services.py
- `listar_tipos_menu()` --uses--> `TipoMenu`  [INFERRED]
  admin/src/core/catalogos/queries.py → admin/src/core/models/tipo_menu.py
- `listar_tipos_personal()` --uses--> `TipoPersonal`  [INFERRED]
  admin/src/core/catalogos/queries.py → admin/src/core/models/tipo_personal.py

## Import Cycles
- 2-file cycle: `portal/src/components/ui/button/Button.vue -> portal/src/components/ui/button/index.ts -> portal/src/components/ui/button/Button.vue`

## Hyperedges (group relationships)
- **Interfaz Privada de Administración en Flask/Jinja** — admin_src_web_templates_layout_layout, admin_src_web_templates_users_index_index, admin_src_web_templates_sectores_index_index, admin_src_web_templates_personal_index_index [INFERRED 0.85]

## Communities (142 total, 50 thin omitted)

### Community 0 - "database.py"
Cohesion: 0.06
Nodes (17): BaseModel, CreationTimestampMixin, SoftDeleteMixin, TimestampMixin, Cupo, Operacion, Pedido, Permiso (+9 more)

### Community 1 - "validar_filtros_autorizacion"
Cohesion: 0.11
Nodes (10): _validar_fecha(), validar_filtros_autorizacion(), _validar_id(), validar_fecha_comidas_persona(), validar_filtros_comidas_autorizadas(), _es_id(), validar_entrega(), validar_filtros_resumen_entregas() (+2 more)

### Community 2 - "listar_tipos_personal"
Cohesion: 0.14
Nodes (5): listar_tipos_comida(), listar_tipos_menu(), obtener_tipos_comida(), obtener_tipos_menu(), obtener_tipos_personal()

### Community 3 - "test_entregas_api.py"
Cohesion: 0.06
Nodes (29): _cantidad_entregas(), _cuerpo(), _entrega_de(), _post(), test_autentica_antes_de_validar(), test_cuerpo_invalido(), test_detalle_entrega_devuelve_la_estructura_del_registro(), test_detalle_entrega_inexistente_responde_404() (+21 more)

### Community 4 - "test_pedidos_api.py"
Cohesion: 0.08
Nodes (20): _crear_pedido_con_compromisos(), _payload(), pedido_editable(), _preparar_pedido(), test_cuenta_una_vez_autorizaciones_y_entregas_distintas(), test_endpoint_aplica_la_misma_lista_a_cada_comida(), test_endpoint_guarda_estado_regular_y_excepcion_segun_el_cupo(), test_endpoint_rechaza_comidas_repetidas_en_la_lista() (+12 more)

### Community 5 - "Personal"
Cohesion: 0.13
Nodes (9): Estado, preparar(), test_exclusiones_y_permisos(), test_generacion_con_pedido_simultaneo_postgresql(), test_generacion_simultanea_postgresql(), enviar(), test_generar_y_repetir_sin_duplicar(), test_omite_persona_ya_asignada_en_otro_sector() (+1 more)

### Community 6 - "auth/services.py"
Cohesion: 0.04
Nodes (37): AuthError, IncorrectPasswordError, token_esta_revocado(), _autenticar(), autenticar_admin(), autenticar_api(), _check_password(), generar_token_api() (+29 more)

### Community 7 - "authorizations.py"
Cohesion: 0.08
Nodes (12): listar_cupos(), obtener_sector_activo_de_jefe(), obtener_cupo_visible(), obtener_listado_cupos(), serializar_cupo(), _filtro_id(), _id_valido(), validar_filtros_api() (+4 more)

### Community 8 - "sectores/queries.py"
Cohesion: 0.08
Nodes (13): Rol, get_jefes_en_otro_sector(), get_users_by_ids(), listar_jefes_servicio(), listar_sectores(), tiene_asociaciones(), tiene_jefes_activos(), evaluar_retiro() (+5 more)

### Community 9 - "test_cupos_api.py"
Cohesion: 0.07
Nodes (18): _crear_cupo(), datos_cupo(), test_alimentacion_crea_cupo(), test_alimentacion_modifica_cupo(), test_alimentacion_y_comedor_obtienen_detalle(), test_cupo_inexistente_responde_404(), test_datos_invalidos_responden_400(), test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno() (+10 more)

### Community 10 - "constants.py"
Cohesion: 0.08
Nodes (9): _como_texto(), validar_filtros_personal(), _validar_id(), validar_id_recurso(), personnel(), API REST para interfaces operativas de Vue.js con Autenticación Bearer, Gestión de Cupos: Clasificación Automática Regular / Excepción, Especificación Trabajo Integrador 2026: Sistema Servicio de Alimentación (+1 more)

### Community 11 - "config.py"
Cohesion: 0.12
Nodes (5): Config, DevelopmentConfig, ProductionConfig, TestingConfig, test_sql_respeta_asociacion_y_email_existentes()

### Community 12 - "comidas_autorizadas/services.py"
Cohesion: 0.17
Nodes (7): listar_comidas_autorizadas(), obtener_comidas_autorizadas_persona(), _serializar_comida(), _serializar_persona(), _serializar_totales(), index_comidas_autorizadas(), show_comidas_autorizadas()

### Community 13 - "personal_admin.py"
Cohesion: 0.10
Nodes (14): listar_tipos_personal(), listar_sectores_activos(), create(), delete(), edit(), _form_data(), import_page(), index() (+6 more)

### Community 14 - "test_users_controller.py"
Cohesion: 0.08
Nodes (16): _login_admin(), _login_jefe(), test_users_create_exitoso(), test_users_create_jefe_servicio_con_sector(), test_users_create_validaciones(), test_users_delete_administrador_rechazado(), test_users_edit_y_update(), test_users_index_filtros_y_orden() (+8 more)

### Community 15 - "test_resumenes_api.py"
Cohesion: 0.08
Nodes (15): test_agrupamiento_con_filtros_y_sin_resultados(), test_agrupamiento_invalido(), test_agrupamientos(), test_alcance_del_jefe(), test_autentica_antes_de_validar(), test_detalle_existente_separa_pedidas_y_autorizadas(), test_excluye_pedidos_eliminados(), test_filtros_invalidos() (+7 more)

### Community 16 - "edit"
Cohesion: 0.12
Nodes (12): confirm_delete(), create(), delete(), edit(), _form_data(), _get_tipo_menu_or_404(), index(), new() (+4 more)

### Community 17 - "error.py"
Cohesion: 0.13
Nodes (12): bad_request(), _build_response(), conflict(), forbidden(), http_exception(), HTTPError, internal_server_error(), method_not_allowed() (+4 more)

### Community 18 - "test_comidas_autorizadas_api.py"
Cohesion: 0.08
Nodes (17): _filas_csv(), _get(), test_alimentacion_tambien_consulta(), test_autentica_antes_de_validar(), test_csv_neutraliza_formulas_en_datos_de_personas(), test_exportacion_exige_rango_formato_y_rol(), test_exportaciones_csv_filtran_y_no_paginar(), test_filtros_combinables() (+9 more)

### Community 19 - "test_sectores_jefes_web.py"
Cohesion: 0.06
Nodes (24): get_configuracion(), _guardar(), _sesion(), test_administrador_guarda_el_mensaje(), test_el_mensaje_guardado_se_muestra_en_el_formulario(), test_el_mensaje_se_guarda_sin_espacios_en_los_extremos(), test_formulario_valida_en_cliente_el_mensaje_obligatorio(), test_modificar_un_mensaje_existente() (+16 more)

### Community 20 - "create_app"
Cohesion: 0.09
Nodes (13): ensure_created(), init_app(), reset_db(), autenticar_peticion_api(), register_api_blueprints(), register_blueprints(), register_hooks(), check_web_authentication() (+5 more)

### Community 21 - "test_sectores_jefes.py"
Cohesion: 0.16
Nodes (12): _asignar(), _crear_sector(), _crear_usuarios(), test_asigna_un_jefe_sin_sector_a_sector_activo(), test_asigna_varios_jefes_al_mismo_sector(), test_reactivar_y_asignar_en_el_mismo_envio(), test_rechaza_jefe_activo_en_sector_inactivo(), test_rechaza_jefe_asociado_a_otro_sector() (+4 more)

### Community 22 - "Sector"
Cohesion: 0.08
Nodes (18): Autorizacion, Personal, Sector, TipoMenu, TipoPersonal, listar_personal(), get_tipo_menu_by_id(), obtener_tipo_menu() (+10 more)

### Community 23 - "autorizar_pedido"
Cohesion: 0.10
Nodes (11): listar_solicitudes_activas(), obtener_datos_generales_pedido(), obtener_detalle_para_autorizacion(), obtener_estado_por_nombre(), obtener_pedido_activo(), obtener_ultima_autorizacion(), pedido_tiene_autorizaciones_positivas(), serializar_detalle_autorizacion() (+3 more)

### Community 24 - "test_seed_integral.py"
Cohesion: 0.09
Nodes (15): _get_or_create(), seed_database(), caso(), ensure(), persona(), test_seed_crea_desayuno_de_quirofano_hoy_autorizado_y_entregado(), _login(), _pedido() (+7 more)

### Community 25 - "_sesion"
Cohesion: 0.11
Nodes (11): _activar(), _guardar_desde_settings(), _sesion(), test_activar_bloquea_la_api_con_el_mensaje(), test_activar_sin_mensaje_muestra_error_y_no_bloquea(), test_desactivar_restablece_el_funcionamiento(), test_el_administrador_sigue_operando_en_mantenimiento(), test_mantenimiento_bloquea_a_los_roles_operativos() (+3 more)

### Community 26 - "**Ampliaciones de la API**"
Cohesion: 0.13
Nodes (15): **Ampliaciones de la API**, **Autenticación**, **Cupos por sector**, **Entregas**, **Exportaciones**, `GET /api/authorized-meals y GET /api/summaries/* — exportación a CSV.`, `GET /api/configuration — consultar parámetros generales necesarios para las interfaces.`, `GET /api/personnel, GET /api/personnel/{person_id} y GET /api/sectors/{sector_id}/personnel — sector actual en lugar de asignación vigente.` (+7 more)

### Community 27 - "authorizations/services.py"
Cohesion: 0.05
Nodes (34): crearCupo(), listarCupos(), modificarCupo(), validarCupo(), cantidad, cantidadEditada, cargando, cargarCupos() (+26 more)

### Community 28 - "test_personal_baja.py"
Cohesion: 0.14
Nodes (9): _cliente_autenticado(), _crear_historial(), test_baja_con_historial_desactiva_sin_ocultar(), test_baja_sin_historial_es_logica(), test_baja_sin_sesion_responde_401_antes_de_buscar(), test_comedor_no_puede_dar_de_baja(), test_jefe_no_puede_retirar_personal_ajeno_ni_residentes(), test_jefe_sin_sector_no_puede_dar_de_baja() (+1 more)

### Community 29 - "test_personal_import_web.py"
Cohesion: 0.17
Nodes (8): _crear_catalogos(), _csv(), _sesion_admin(), test_api_importacion_requiere_administrador(), test_importacion_administrativa_no_se_expone_en_api(), test_pantalla_html_identifica_personas_no_importadas(), test_pantalla_html_muestra_informe(), test_pantalla_html_muestra_listado_y_alta()

### Community 30 - "test_configuracion.py"
Cohesion: 0.14
Nodes (7): _normalizar_modo_mantenimiento(), validar_configuracion(), test_actualizar_configuracion_crea_fila_unica(), test_obtener_configuracion_no_crea_fila_si_falta(), test_validar_configuracion_acepta_paginacion_en_rango(), test_validar_configuracion_rechaza_paginacion_fuera_de_rango(), test_validar_configuracion_requiere_mensaje_si_mantenimiento_activo()

### Community 31 - "users/services.py"
Cohesion: 0.05
Nodes (21): _configuracion_por_defecto(), obtener_configuracion(), obtener_elementos_por_pagina(), serializar_configuracion(), max_cantidad_autorizada_o_entregada(), obtener_cupo(), obtener_cupo_por_id(), obtener_sector() (+13 more)

### Community 32 - "pytest"
Cohesion: 0.13
Nodes (11): _agregar_rechazo(), ImportacionCsvError, importar_personal_csv(), import_file(), _archivo_csv(), _crear_catalogos(), test_importacion_completa_exitosa(), test_importacion_descarta_sector_de_residente() (+3 more)

### Community 33 - "_responder_resumen"
Cohesion: 0.13
Nodes (7): test_cabecera_invalida_responde_401(), test_claims_invalidos_no_producen_500(), test_id_fuera_de_rango_no_llega_a_base(), test_login_operativo_permite_usar_token_sin_cookie(), test_login_rechaza_cuerpos_invalidos_sin_excepciones(), test_personal_rechaza_filtros_invalidos(), test_token_no_habilita_usuario_retirado()

### Community 34 - "test_tipos_menu_controller.py"
Cohesion: 0.14
Nodes (7): client(), _login(), test_acceso_no_autenticado_redirige_a_login(), test_alta_tipo_menu_flujo(), test_edicion_tipo_menu_flujo(), test_listado_tipos_menu_y_filtros(), test_roles_no_administradores_responden_403()

### Community 35 - "crear_pedido"
Cohesion: 0.25
Nodes (4): obtener_personal_por_ids(), crear_pedido(), _obtener_personal_valido(), _respuesta_error()

### Community 36 - "update"
Cohesion: 0.05
Nodes (37): Botón fantasma (contorno sobre oscuro), Botón principal relleno (Menta), Botón principal sobre fondo claro (Verde Ludovica), Cifra destacada (resumen), Componentes, Continuidad con la administración, Contrastes verificados (WCAG 2.1), Elevación (+29 more)

### Community 37 - "controllers/sectores.py"
Cohesion: 0.09
Nodes (20): confirm_delete(), create(), delete(), edit(), _form_data(), _get_sector_or_404(), index(), new() (+12 more)

### Community 38 - "edit"
Cohesion: 0.15
Nodes (6): _configuracion_a_form(), edit(), _form_data(), _render_form(), update(), Template Jinja: configuracion/form.html

### Community 39 - "test_api_seguridad.py"
Cohesion: 0.08
Nodes (11): test_alimentacion_crea_residente_y_comedor_no_modifica(), test_api_sectores_es_json_y_conserva_inactivos(), test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt(), test_catalogos_devuelven_datos_completos(), test_jefe_no_modifica_ajenos_residentes_ni_traslada(), test_jefe_no_puede_consultar_catalogo_de_sectores(), test_logout_revoca_token_en_base(), test_personal_del_jefe_se_limita_en_backend() (+3 more)

### Community 40 - "seed_database"
Cohesion: 0.24
Nodes (4): app(), bearer_headers(), headers(), password_hash_api()

### Community 41 - "resumenes/services.py"
Cohesion: 0.09
Nodes (11): obtener_sector_activo_de_jefe(), delete_pedido(), obtener_detalle_pedido(), obtener_pedidos(), validar_filtros_pedidos(), consultar_cantidades_comidas(), _comparar_cantidades(), obtener_resumen_comidas() (+3 more)

### Community 42 - "test_api_seguridad.py"
Cohesion: 0.07
Nodes (25): emits, forwarded, props, delegatedProps, emits, forwarded, props, delegatedProps (+17 more)

### Community 43 - "resumenes.py"
Cohesion: 0.13
Nodes (10): agrupar_totales(), _celda(), generar_csv(), obtener_totales(), validar_filtros_exportacion(), consultar_comidas_autorizadas(), _responder_resumen(), resumen_autorizaciones() (+2 more)

### Community 44 - "modificar_pedido"
Cohesion: 0.11
Nodes (14): emits, modelValue, props, props, props, props, props, props (+6 more)

### Community 45 - "test_seed_sql_pgadmin.py"
Cohesion: 0.13
Nodes (8): _filas(), test_seed_revierte_altas_si_falla_el_commit(), _ejecutar(), test_sql_conserva_seed_python_preexistente(), test_sql_error_revierte_toda_la_carga(), test_sql_fechas_relativas_en_limites_de_calendario(), test_sql_recorridos_integrales(), test_sql_sin_ids_fijos_y_equivalencia_con_python()

### Community 46 - "db"
Cohesion: 0.15
Nodes (12): environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+4 more)

### Community 47 - "sectores/validators.py"
Cohesion: 0.07
Nodes (13): crear_sector(), _hay_jefes_nuevos(), modificar_sector(), _entero_positivo(), validar_filtros_listado(), validar_ids_jefes(), validar_sector(), _crear_jefe() (+5 more)

### Community 48 - "_solicitudes_activas"
Cohesion: 0.12
Nodes (9): _solicitudes_activas(), test_delete_sigue_funcionando_con_bloqueo_de_pedido(), test_put_controla_pedido_sector_y_estado(), test_put_identico_es_idempotente_y_no_se_cuenta_a_si_mismo(), test_put_respeta_regulares_y_duplicados_de_otros_pedidos(), test_put_rollback_si_falla_commit(), test_put_solo_jefe(), test_put_valida_personal() (+1 more)

### Community 49 - "pedidos/validators.py"
Cohesion: 0.10
Nodes (20): aliases, components, composables, lib, ui, utils, font, iconLibrary (+12 more)

### Community 50 - "test_sectores_activo.py"
Cohesion: 0.09
Nodes (23): generarAlmuerzosResidentes(), listarPersonal(), listarTiposPersonal(), validarPeriodo(), cargando, cargarResidentes(), confirmar(), desde (+15 more)

### Community 52 - "validar_tipo_menu"
Cohesion: 0.12
Nodes (9): get_tipo_menu_by_nombre(), crear_tipo_menu(), modificar_tipo_menu(), validar_tipo_menu(), test_validar_tipo_menu_datos_validos(), test_validar_tipo_menu_estado_invalido(), test_validar_tipo_menu_inactivo(), test_validar_tipo_menu_nombre_demasiado_largo() (+1 more)

### Community 53 - "listar_pedidos_autorizacion"
Cohesion: 0.12
Nodes (8): _condiciones_pedidos_autorizacion(), listar_fechas_con_pedidos(), listar_pedidos_para_autorizacion(), resumir_solicitudes_por_pedido(), listar_pedidos_autorizacion(), obtener_detalle_pedido_autorizacion(), get_authorization_detail(), list_authorizations()

### Community 54 - "**Etapa 2**"
Cohesion: 0.20
Nodes (10): **Descripción**, **Descripción**, **Diseño responsive y accesibilidad**, **Etapa 2**, **Manejo de errores y validaciones**, **Modo mantenimiento y configuración**, **Notas**, **Requerimientos funcionales** (+2 more)

### Community 55 - "serializar_usuario_api"
Cohesion: 0.11
Nodes (7): serializar_usuario_api(), me(), create_personal_route(), index_personal(), show_personal(), soft_delete_personal_route(), update_personal_route()

### Community 56 - "personal/queries.py"
Cohesion: 0.13
Nodes (7): registrar_entrega(), Entrega, get_personal_by_dni(), get_tipo_menu_by_id(), get_tipo_personal_by_id(), tiene_historial_personal(), test_put_no_modifica_historial_aun_si_estado_es_confirmado()

### Community 57 - "_rutas_api"
Cohesion: 0.06
Nodes (8): ApiError, configurarHttp(), http, Manejadores, Parametros, Parametros, Parametros, TipoResumen

### Community 58 - "users/validators.py"
Cohesion: 0.25
Nodes (4): _rutas_api(), test_api_siempre_responde_json_y_no_expone_formularios(), test_cookie_administrativa_no_autentica_la_api(), test_toda_la_api_exige_bearer_antes_de_procesar_datos()

### Community 59 - "tipos_menu/validators.py"
Cohesion: 0.25
Nodes (3): _entero_positivo(), validar_filtros_listado(), test_validar_filtros_listado()

### Community 61 - "personal/services.py"
Cohesion: 0.08
Nodes (16): find_personal_by_id(), get_personal_by_dni_excluyendo_id(), _catalogos_para_importacion(), crear_personal(), crear_personal_operativo(), modificar_personal(), _normalizar_nombre_csv(), obtener_listado_personal() (+8 more)

### Community 62 - "layout.js"
Cohesion: 0.31
Nodes (4): guardarPreferencia(), isSidebarHidden(), setSidebarHidden(), syncDesktopToggle()

### Community 63 - "users/validators.py"
Cohesion: 0.31
Nodes (4): _id_positivo(), _texto(), validar_alta_usuario(), validar_modificacion_usuario()

### Community 64 - "evaluar_retiro"
Cohesion: 0.22
Nodes (5): contar_personal_asociado(), contar_solicitudes_asociadas(), tiene_asociaciones(), evaluar_retiro(), retirar_tipo_menu()

### Community 65 - "_obtener_regulares_y_validar_duplicados"
Cohesion: 0.29
Nodes (3): obtener_solicitudes_del_periodo(), _fecha_de_registro(), _obtener_regulares_y_validar_duplicados()

### Community 66 - "router/index.ts"
Cohesion: 0.06
Nodes (39): ETIQUETAS, store, Rol, ROL_JEFE_SERVICIO, ROL_SECTOR_COMEDOR, ROL_SERVICIO_ALIMENTACION, ROLES_OPERATIVOS, RUTA_INICIAL (+31 more)

### Community 67 - "roles_required"
Cohesion: 0.06
Nodes (12): reject_request(), update_authorization(), meal_types(), menu_types(), personnel_types(), show(), roles_required(), create_entrega() (+4 more)

### Community 68 - "validar_filtros_api"
Cohesion: 0.29
Nodes (3): validar_filtros_api(), index(), show()

### Community 69 - "listar_entregas"
Cohesion: 0.12
Nodes (8): listar_entregas(), obtener_detalle_entrega(), obtener_resumen_entregas(), serializar_entrega(), validar_filtros_entregas(), get_entrega(), get_resumen_entregas(), list_entregas()

### Community 71 - "_obtener_comidas_y_cupos"
Cohesion: 0.07
Nodes (14): validar_datos_pedido(), _validar_fecha_iso(), _validar_id_persona(), _validar_personas(), validar_reemplazo_pedido(), catalogos(), pedidos_sector(), residentes_activos() (+6 more)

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
Cohesion: 0.11
Nodes (14): listar_roles(), logout(), create(), delete(), edit(), _form_data(), index(), new() (+6 more)

### Community 79 - "_get_tipo_menu_or_404"
Cohesion: 0.07
Nodes (24): exportarAutorizaciones(), listarSectores(), listarTiposComida(), listarTiposMenu(), Parametros, cargando, cargarCatalogos(), catalogosError (+16 more)

### Community 80 - "**Requisitos técnicos y pautas de trabajo**"
Cohesion: 0.33
Nodes (5): 1 Requisitos técnicos, 2 Pautas de trabajo y entrega, 3 Información del servidor, Aclaraciones del 2/11, **Requisitos técnicos y pautas de trabajo**

### Community 81 - "_obtener_comidas_y_cupos"
Cohesion: 0.33
Nodes (3): bloquear_cupos(), obtener_comidas_por_nombre(), _obtener_comidas_y_cupos()

### Community 82 - "**Módulo de Carga de Pedidos**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Módulo de Carga de Pedidos**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 83 - "modificar_pedido"
Cohesion: 0.33
Nodes (3): obtener_pedido_por_id(), pedido_tiene_historial(), modificar_pedido()

### Community 84 - "**Módulo de Autorización**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Módulo de Autorización**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 85 - "**Reportes y Estadísticas**"
Cohesion: 0.33
Nodes (6): **Descripción**, **Endpoints sugeridos**, **Notas**, **Permisos**, **Reportes y Estadísticas**, **Requerimientos funcionales**

### Community 86 - "app_sql"
Cohesion: 0.33
Nodes (3): app_sql(), carga_sql(), cargar()

### Community 87 - "**Autorización de pedidos**"
Cohesion: 0.33
Nodes (6): **Autorización de pedidos**, `GET /api/authorization-dates — fechas con pedidos registrados.`, `POST /api/authorizations/{request_id}/reject — motivo obligatorio y días anteriores.`, `POST /api/resident-lunches — generar los almuerzos de los residentes.`, `PUT /api/authorizations/{request_id} — cambios simultáneos sobre un pedido.`, `PUT /api/authorizations/{request_id} — corrección de autorizaciones y días anteriores.`

### Community 90 - "**Login y manejo de sesión**"
Cohesion: 0.40
Nodes (5): **Descripción**, **Login y manejo de sesión**, **Notas**, **Permisos**, **Requerimientos funcionales**

### Community 91 - "**Pedidos de comidas**"
Cohesion: 0.33
Nodes (3): actualizar_configuracion(), test_mantenimiento_exige_token_antes_del_bloqueo(), test_paginacion_configurada_se_aplica_a_consultas_api()

### Community 96 - "**Pedidos de comidas**"
Cohesion: 0.40
Nodes (5): **Pedidos de comidas**, `POST /api/requests — un pedido por sector y fecha.`, `POST /api/requests y PUT /api/requests/{request_id} — validación de residentes entre sectores.`, `POST, PUT y DELETE /api/requests — horario de corte y fechas pasadas.`, `POST y PUT /api/requests — criterio para determinar las excepciones.`

### Community 97 - "tsconfig.json"
Cohesion: 0.40
Nodes (4): compilerOptions, paths, files, references

### Community 98 - "**Arquitectura de la aplicación frontend**"
Cohesion: 0.50
Nodes (4): **Arquitectura de la aplicación frontend**, **Descripción**, **Notas**, **Requerimientos funcionales**

### Community 99 - "**Layout y navegación**"
Cohesion: 0.50
Nodes (4): **Descripción**, **Layout y navegación**, **Notas**, **Requerimientos funcionales**

### Community 103 - "register_mantenimiento"
Cohesion: 0.20
Nodes (5): estado_mantenimiento(), es_ruta_bloqueable(), register_mantenimiento(), bloquear_api_en_mantenimiento(), test_rutas_bloqueables()

### Community 110 - "test_catalogos_devuelven_datos_completos"
Cohesion: 0.43
Nodes (4): Props, props, buttonVariants, ButtonVariants

### Community 134 - "decorate"
Cohesion: 0.40
Nodes (3): decorate(), token_required(), wrapped()

## Knowledge Gaps
- **13 isolated node(s):** `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor`, `Rúbrica de Evaluación y Verificación (CRI-01 a CRI-39)`, `Diagrama/Recurso: favicon.webp` (+8 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1231 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **50 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `admin_required()` connect `admin_required` to `pytest`, `controllers/sectores.py`, `edit`, `auth/services.py`, `personal_admin.py`, `edit`, `web/__init__.py`, `login_required`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `BaseModel` (e.g. with `seed_database()` and `app()`) actually correct?**
  _`BaseModel` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `web`, `@vue/tsconfig/tsconfig.dom.json`, `Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor` to the rest of the system?**
  _13 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `database.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06116207951070336 - nodes in this community are weakly interconnected._
- **Why does `Sector` connect `Sector` to `database.py`, `validar_filtros_autorizacion`, `pytest`, `test_pedidos_api.py`, `Personal`, `auth/services.py`, `sectores/queries.py`, `test_cupos_api.py`, `personal_admin.py`, `test_seed_sql_pgadmin.py`, `sectores/validators.py`, `_solicitudes_activas`, `test_personal_import_web.py`, `test_sectores_jefes_web.py`, `test_sectores_jefes.py`, `personal/queries.py`, `personal/services.py`, `users/services.py`?**
  _High betweenness centrality (0.018) - this node is a cross-community bridge._
- **Are the 33 inferred relationships involving `Sector` (e.g. with `listar_personal()` and `_catalogos_para_importacion()`) actually correct?**
  _`Sector` has 33 INFERRED edges - model-reasoned connections that need verification._
- **Should `validar_filtros_autorizacion` be split into smaller, more focused modules?**
  _Cohesion score 0.10846560846560846 - nodes in this community are weakly interconnected._