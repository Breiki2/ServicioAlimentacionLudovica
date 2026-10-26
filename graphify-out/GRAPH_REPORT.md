# Graph Report - code  (2026-10-26)

## Corpus Check
- 170 files · ~79,042 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 3, .csv 1, .css 1)

## Summary
- 1734 nodes · 3650 edges · 124 communities (75 shown, 49 thin omitted)
- Extraction: 93% EXTRACTED · 7% INFERRED · 0% AMBIGUOUS · INFERRED: 245 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Models Queries Database
- Entregas Validators Services
- Queries Models Api
- Entregas Api Entrega
- Pedidos Api Put
- Authorizations Queries Autorizacion
- Auth Exceptions Users
- Pedidos Api Services
- Users Queries Services
- Cupos Api Cupo
- Api Personal Validators
- Users Controllers Decorators
- Personal Services Validators
- Personal Controllers Templates
- Users Controller Administrador
- Resumenes Api Filtros
- Personal Queries Menu
- Handlers Error Register
- Comidas Autorizadas Api
- Mensaje Configuracion Queries
- Database App Api
- Jefes Sectores Sector
- Services Cupos Sectores
- Jefes Sectores Sector
- Seed Integral Altas
- Mantenimiento Activar Bloquea
- Config Sql Seed
- Personal Api Auth
- Baja Personal Sin
- Personal Import Pantalla
- Configuracion Validators Validar
- Cupos Queries Obtener
- Configuracion Controllers Form
- Resumenes Api Services
- Menu Tipos Controller
- Comidas Autorizadas Services
- Tipos Menu Controllers
- Sectores Controllers Form
- Api Seguridad Invalidos
- Sectores Rol Seed
- Seed Database Integral
- Api Seguridad Token
- Auth Services Api
- Cupos Api Services
- Pedidos Queries Services
- Sql Seed Pgadmin
- Docker Compose Environment
- Catalogos Services Queries
- Pedidos Services Crear
- Pedidos Validators Validar
- Activo Sectores Sector
- Menu Tipos Controllers
- Menu Tipos Validar
- Personal Import Importacion
- Sectores Queries Services
- Conftest Headers Bearer
- Cupos Validators Validar
- Sectores Services Validators
- Users Validators Validar
- Tipos Menu Validators
- Api Decorators Required
- Controllers Sectores Get
- Static Layout Aplicartema
- Mantenimiento Configuracion Services
- Pedidos Services Obtener
- Sectores Validators Activo
- Tipos Menu Queries
- Menu Tipos Controllers
- Api Seguridad 103
- Sectores Api Validators
- Api Seguridad Configuracion
- Pedidos Queries Cupos
- Sectores Queries Get
- Sql Seed Pgadmin
- Configuracion Api Token
- Configuracion Controller Settings
- Configuracion Api Services
- Pedidos Services Errorpedido
- Personal Services Import
- Menu Tipos Controllers
- Authorizations Api Get
- Comidas Autorizadas Api
- Controllers Auth Login
- Pedidos Queries Obtener
- Pedidos Queries Solicitudes
- Etapa1 Trabajo Integrador
- Baja Personal Error
- Tipos Menu Controller
- Configuracion Services Por
- Menu Tipos 122
- Menu Tipos Crear
- Api Seguridad 172
- Api Seguridad 280
- Api Seguridad 291
- Api Seguridad 345
- Api Seguridad 375
- Api Seguridad 404
- Api Seguridad 418
- Api Seguridad Crea
- Api Seguridad 510
- Api Seguridad 670
- Rubrica Evaluacion
- Guia Demostracion Demo
- Modelo Conceptual
- Modelo Físico
- Modelo Lógico
- Favicon Static
- Hospital Static
- Hospital Static
- Hospital Fondo Static
- Hospital Static
- Claude
- Pkg
- Readme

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
- `token_esta_revocado()` --uses--> `TokenRevocado`  [INFERRED]
  admin/src/core/auth/queries.py → admin/src/core/models/token_revocado.py
- `_autenticar()` --uses--> `User`  [INFERRED]
  admin/src/core/auth/services.py → admin/src/core/models/user.py
- `autenticar_api()` --uses--> `User`  [INFERRED]
  admin/src/core/auth/services.py → admin/src/core/models/user.py
- `autenticar_admin()` --uses--> `User`  [INFERRED]
  admin/src/core/auth/services.py → admin/src/core/models/user.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Interfaz Privada de Administración en Flask/Jinja** — admin_src_web_templates_layout_layout, admin_src_web_templates_users_index_index, admin_src_web_templates_sectores_index_index, admin_src_web_templates_personal_index_index [INFERRED 0.85]
- **Modelado de Datos Relacionales: Conceptual, Lógico y Físico** — admin_modelo_conceptual_v3_modelo_conceptual_v3 [EXTRACTED 1.00]

## Communities (124 total, 49 thin omitted)

### Community 0 - "Models Queries Database"
Cohesion: 0.07
Nodes (9): BaseModel, CreationTimestampMixin, SoftDeleteMixin, TimestampMixin, Configuracion, Operacion, TipoOperacion, TokenRevocado (+1 more)

### Community 1 - "Entregas Validators Services"
Cohesion: 0.05
Nodes (24): _validar_fecha(), validar_filtros_autorizacion(), _validar_id(), bloquear_solicitudes_autorizadas(), validar_fecha_comidas_persona(), validar_filtros_comidas_autorizadas(), consultar_resumen_entregas(), listar_entregas() (+16 more)

### Community 2 - "Queries Models Api"
Cohesion: 0.05
Nodes (25): listar_entregas(), obtener_entrega(), Cupo, Entrega, Estado, Pedido, Permiso, ProgramacionPedido (+17 more)

### Community 3 - "Entregas Api Entrega"
Cohesion: 0.06
Nodes (29): _cantidad_entregas(), _cuerpo(), _entrega_de(), _post(), test_autentica_antes_de_validar(), test_cuerpo_invalido(), test_detalle_entrega_devuelve_la_estructura_del_registro(), test_detalle_entrega_inexistente_responde_404() (+21 more)

### Community 4 - "Pedidos Api Put"
Cohesion: 0.05
Nodes (27): _crear_pedido_con_compromisos(), _payload(), pedido_editable(), _solicitudes_activas(), test_cuenta_una_vez_autorizaciones_y_entregas_distintas(), test_delete_sigue_funcionando_con_bloqueo_de_pedido(), test_endpoint_guarda_estado_regular_y_excepcion_segun_el_cupo(), test_endpoint_rechaza_comidas_repetidas_en_la_lista() (+19 more)

### Community 5 - "Authorizations Queries Autorizacion"
Cohesion: 0.06
Nodes (20): _condiciones_pedidos_autorizacion(), listar_fechas_con_pedidos(), listar_pedidos_para_autorizacion(), listar_solicitudes_activas(), obtener_datos_generales_pedido(), obtener_detalle_para_autorizacion(), obtener_estado_por_nombre(), obtener_pedido_activo() (+12 more)

### Community 6 - "Auth Exceptions Users"
Cohesion: 0.08
Nodes (17): AuthError, IncorrectPasswordError, _autenticar(), autenticar_admin(), autenticar_api(), _check_password(), validar_credenciales(), get_sector_by_id() (+9 more)

### Community 7 - "Pedidos Api Services"
Cohesion: 0.06
Nodes (16): obtener_sector_activo_de_jefe(), delete_pedido(), obtener_detalle_pedido(), obtener_pedidos(), validar_filtros_pedidos(), reject_request(), update_authorization(), menu_types() (+8 more)

### Community 8 - "Users Queries Services"
Cohesion: 0.10
Nodes (17): hash_password(), User, find_rol_by_nombre(), find_sector_id_by_user_id(), find_user_by_dni(), find_user_by_email(), find_user_by_email_excluding(), find_user_by_id() (+9 more)

### Community 9 - "Cupos Api Cupo"
Cohesion: 0.07
Nodes (18): _crear_cupo(), datos_cupo(), test_alimentacion_crea_cupo(), test_alimentacion_modifica_cupo(), test_alimentacion_y_comedor_obtienen_detalle(), test_cupo_inexistente_responde_404(), test_datos_invalidos_responden_400(), test_jefe_lista_solo_su_sector_y_rechaza_filtro_ajeno() (+10 more)

### Community 10 - "Api Personal Validators"
Cohesion: 0.11
Nodes (3): validar_filtros_personal(), validar_id_recurso(), personnel()

### Community 11 - "Users Controllers Decorators"
Cohesion: 0.08
Nodes (15): listar_roles(), listar_sectores_activos(), index(), create(), delete(), edit(), _form_data(), index() (+7 more)

### Community 12 - "Personal Services Validators"
Cohesion: 0.09
Nodes (16): find_personal_by_id(), get_personal_by_dni_excluyendo_id(), _agregar_rechazo(), crear_personal(), crear_personal_operativo(), importar_personal_csv(), modificar_personal(), obtener_listado_personal() (+8 more)

### Community 13 - "Personal Controllers Templates"
Cohesion: 0.08
Nodes (20): create(), delete(), edit(), _form_data(), import_file(), import_page(), new(), _personal_form() (+12 more)

### Community 14 - "Users Controller Administrador"
Cohesion: 0.08
Nodes (16): _login_admin(), _login_jefe(), test_users_create_exitoso(), test_users_create_jefe_servicio_con_sector(), test_users_create_validaciones(), test_users_delete_administrador_rechazado(), test_users_edit_y_update(), test_users_index_filtros_y_orden() (+8 more)

### Community 15 - "Resumenes Api Filtros"
Cohesion: 0.08
Nodes (15): test_agrupamiento_con_filtros_y_sin_resultados(), test_agrupamiento_invalido(), test_agrupamientos(), test_alcance_del_jefe(), test_autentica_antes_de_validar(), test_detalle_existente_separa_pedidas_y_autorizadas(), test_excluye_pedidos_eliminados(), test_filtros_invalidos() (+7 more)

### Community 16 - "Personal Queries Menu"
Cohesion: 0.09
Nodes (13): Personal, TipoMenu, TipoPersonal, get_personal_by_dni(), get_tipo_menu_by_id(), get_tipo_personal_by_id(), listar_personal(), tiene_historial_personal() (+5 more)

### Community 17 - "Handlers Error Register"
Cohesion: 0.13
Nodes (12): bad_request(), _build_response(), conflict(), forbidden(), http_exception(), HTTPError, internal_server_error(), method_not_allowed() (+4 more)

### Community 18 - "Comidas Autorizadas Api"
Cohesion: 0.11
Nodes (13): _get(), test_alimentacion_tambien_consulta(), test_autentica_antes_de_validar(), test_filtros_combinables(), test_filtros_invalidos_o_ausentes(), test_listado_por_fecha_solo_autorizadas_y_totales(), test_paginacion_configurable_con_totales_completos(), test_persona_con_decision_revertida_no_tiene_comidas() (+5 more)

### Community 19 - "Mensaje Configuracion Queries"
Cohesion: 0.13
Nodes (12): get_configuracion(), _guardar(), _sesion(), test_administrador_guarda_el_mensaje(), test_el_mensaje_guardado_se_muestra_en_el_formulario(), test_el_mensaje_se_guarda_sin_espacios_en_los_extremos(), test_formulario_valida_en_cliente_el_mensaje_obligatorio(), test_modificar_un_mensaje_existente() (+4 more)

### Community 20 - "Database App Api"
Cohesion: 0.09
Nodes (11): ensure_created(), init_app(), reset_db(), register_api_blueprints(), register_blueprints(), create_app(), reset_db(), seed_db() (+3 more)

### Community 21 - "Jefes Sectores Sector"
Cohesion: 0.16
Nodes (12): _asignar(), _crear_sector(), _crear_usuarios(), test_asigna_un_jefe_sin_sector_a_sector_activo(), test_asigna_varios_jefes_al_mismo_sector(), test_reactivar_y_asignar_en_el_mismo_envio(), test_rechaza_jefe_activo_en_sector_inactivo(), test_rechaza_jefe_asociado_a_otro_sector() (+4 more)

### Community 22 - "Services Cupos Sectores"
Cohesion: 0.11
Nodes (7): obtener_elementos_por_pagina(), listar_cupos(), obtener_listado_cupos(), obtener_listado_sectores(), obtener_sector(), serializar_sector(), obtener_listado_tipos_menu()

### Community 23 - "Jefes Sectores Sector"
Cohesion: 0.14
Nodes (11): _checkbox(), _datos_form(), _sesion(), test_administrador_asigna_varios_jefes(), test_asignar_jefe_bloqueado_a_sector_inactivo_responde_400(), test_asignar_jefe_de_otro_sector_responde_400(), test_asignar_requiere_rol_administrador(), test_asignar_requiere_sesion() (+3 more)

### Community 24 - "Seed Integral Altas"
Cohesion: 0.14
Nodes (10): _filas(), _login(), _pedido(), _persona(), test_csv_de_demostracion_informa_altas_y_rechazos(), test_seed_conserva_ediciones_bajas_y_configuracion(), test_seed_integridad_del_circuito_y_catalogos(), test_seed_permite_modificar_y_autorizar_por_http() (+2 more)

### Community 25 - "Mantenimiento Activar Bloquea"
Cohesion: 0.11
Nodes (11): _activar(), _guardar_desde_settings(), _sesion(), test_activar_bloquea_la_api_con_el_mensaje(), test_activar_sin_mensaje_muestra_error_y_no_bloquea(), test_desactivar_restablece_el_funcionamiento(), test_el_administrador_sigue_operando_en_mantenimiento(), test_mantenimiento_bloquea_a_los_roles_operativos() (+3 more)

### Community 26 - "Config Sql Seed"
Cohesion: 0.12
Nodes (5): Config, DevelopmentConfig, ProductionConfig, TestingConfig, test_sql_respeta_asociacion_y_email_existentes()

### Community 27 - "Personal Api Auth"
Cohesion: 0.11
Nodes (7): serializar_usuario_api(), me(), create_personal_route(), index_personal(), show_personal(), soft_delete_personal_route(), update_personal_route()

### Community 28 - "Baja Personal Sin"
Cohesion: 0.15
Nodes (8): _cliente_autenticado(), test_baja_con_historial_desactiva_sin_ocultar(), test_baja_sin_historial_es_logica(), test_baja_sin_sesion_responde_401_antes_de_buscar(), test_comedor_no_puede_dar_de_baja(), test_jefe_no_puede_retirar_personal_ajeno_ni_residentes(), test_jefe_sin_sector_no_puede_dar_de_baja(), test_persona_inexistente_responde_404()

### Community 29 - "Personal Import Pantalla"
Cohesion: 0.17
Nodes (8): _crear_catalogos(), _csv(), _sesion_admin(), test_api_importacion_requiere_administrador(), test_importacion_administrativa_no_se_expone_en_api(), test_pantalla_html_identifica_personas_no_importadas(), test_pantalla_html_muestra_informe(), test_pantalla_html_muestra_listado_y_alta()

### Community 30 - "Configuracion Validators Validar"
Cohesion: 0.14
Nodes (7): _normalizar_modo_mantenimiento(), validar_configuracion(), test_actualizar_configuracion_crea_fila_unica(), test_obtener_configuracion_no_crea_fila_si_falta(), test_validar_configuracion_acepta_paginacion_en_rango(), test_validar_configuracion_rechaza_paginacion_fuera_de_rango(), test_validar_configuracion_requiere_mensaje_si_mantenimiento_activo()

### Community 31 - "Cupos Queries Obtener"
Cohesion: 0.12
Nodes (9): max_cantidad_autorizada_o_entregada(), obtener_cupo(), obtener_cupo_por_id(), obtener_sector(), obtener_sector_activo_de_jefe(), obtener_tipo_comida(), crear_cupo(), modificar_cupo() (+1 more)

### Community 32 - "Configuracion Controllers Form"
Cohesion: 0.15
Nodes (7): obtener_configuracion(), _configuracion_a_form(), edit(), _form_data(), _render_form(), update(), Template Jinja: configuracion/form.html

### Community 33 - "Resumenes Api Services"
Cohesion: 0.15
Nodes (7): consultar_cantidades_comidas(), _comparar_cantidades(), obtener_resumen_comidas(), _responder_resumen(), resumen_autorizaciones(), resumen_entregas(), resumen_pedidos()

### Community 34 - "Menu Tipos Controller"
Cohesion: 0.16
Nodes (7): _login(), test_acceso_no_autenticado_redirige_a_login(), test_alta_tipo_menu_flujo(), test_edicion_tipo_menu_flujo(), test_listado_tipos_menu_y_filtros(), test_retiro_tipo_menu_sin_y_con_asociaciones(), test_roles_no_administradores_responden_403()

### Community 35 - "Comidas Autorizadas Services"
Cohesion: 0.19
Nodes (7): _condiciones_comidas_autorizadas(), consultar_comidas_autorizadas(), listar_comidas_autorizadas(), obtener_comidas_autorizadas_persona(), _serializar_comida(), _serializar_persona(), _serializar_totales()

### Community 36 - "Tipos Menu Controllers"
Cohesion: 0.16
Nodes (7): edit(), index(), new(), _render_form(), Template Jinja: tipos_menu/delete.html, Template Jinja: tipos_menu/form.html, Template Jinja: tipos_menu/index.html

### Community 37 - "Sectores Controllers Form"
Cohesion: 0.18
Nodes (8): create(), _form_data(), new(), _render_form(), update(), Template Jinja: sectores/delete.html, Template Jinja: sectores/form.html, Template Jinja: sectores/index.html

### Community 38 - "Api Seguridad Invalidos"
Cohesion: 0.13
Nodes (7): test_cabecera_invalida_responde_401(), test_claims_invalidos_no_producen_500(), test_id_fuera_de_rango_no_llega_a_base(), test_login_operativo_permite_usar_token_sin_cookie(), test_login_rechaza_cuerpos_invalidos_sin_excepciones(), test_personal_rechaza_filtros_invalidos(), test_token_no_habilita_usuario_retirado()

### Community 39 - "Sectores Rol Seed"
Cohesion: 0.14
Nodes (6): Rol, usuarios_api(), _crear_jefe(), test_seed_respeta_sector_previo_del_jefe_y_email_sin_mayusculas(), datos(), datos()

### Community 40 - "Seed Database Integral"
Cohesion: 0.16
Nodes (7): _get_or_create(), seed_database(), caso(), ensure(), persona(), test_seed_crea_desayuno_de_quirofano_hoy_autorizado_y_entregado(), test_seed_fechas_relativas_en_cambio_de_anio_y_mes()

### Community 41 - "Api Seguridad Token"
Cohesion: 0.14
Nodes (6): test_cambio_de_rol_revalida_permisos_y_no_confia_en_jwt(), test_jefe_no_modifica_ajenos_residentes_ni_traslada(), test_me_incluye_sector_del_jefe(), test_preflight_cors_no_ejecuta_operacion_ni_exige_token(), test_token_con_firma_ajena_es_rechazado(), test_token_sin_expiracion_es_rechazado()

### Community 42 - "Auth Services Api"
Cohesion: 0.17
Nodes (5): token_esta_revocado(), generar_token_api(), revocar_token_api(), verificar_token_api(), logout()

### Community 43 - "Cupos Api Services"
Cohesion: 0.15
Nodes (5): serializar_cupo(), create_quota(), index(), show_cupo(), update_quota()

### Community 44 - "Pedidos Queries Services"
Cohesion: 0.17
Nodes (6): obtener_pedido_por_id(), obtener_solicitudes_del_periodo(), pedido_tiene_historial(), _fecha_de_registro(), modificar_pedido(), _obtener_regulares_y_validar_duplicados()

### Community 45 - "Sql Seed Pgadmin"
Cohesion: 0.15
Nodes (6): _ejecutar(), test_sql_conserva_seed_python_preexistente(), test_sql_error_revierte_toda_la_carga(), test_sql_fechas_relativas_en_limites_de_calendario(), test_sql_recorridos_integrales(), test_sql_sin_ids_fijos_y_equivalencia_con_python()

### Community 46 - "Docker Compose Environment"
Cohesion: 0.15
Nodes (12): environment, image, ports, restart, volumes, POSTGRES_DB, POSTGRES_PASSWORD, POSTGRES_USER (+4 more)

### Community 47 - "Catalogos Services Queries"
Cohesion: 0.17
Nodes (4): listar_tipos_menu(), listar_tipos_personal(), obtener_tipos_menu(), obtener_tipos_personal()

### Community 48 - "Pedidos Services Crear"
Cohesion: 0.20
Nodes (3): crear_pedido(), generar_fechas(), _respuesta_error()

### Community 49 - "Pedidos Validators Validar"
Cohesion: 0.23
Nodes (5): validar_datos_pedido(), _validar_fecha_iso(), _validar_id_persona(), _validar_personas(), validar_reemplazo_pedido()

### Community 50 - "Activo Sectores Sector"
Cohesion: 0.17
Nodes (4): test_alta_sector_informa_error_en_activo(), test_sector_con_jefe_activo_no_se_desactiva_ni_retira(), test_sector_con_jefe_inactivo_se_desactiva_conservando_asociacion(), test_seed_funciona_con_sector_activo()

### Community 51 - "Menu Tipos Controllers"
Cohesion: 0.18
Nodes (6): get_tipo_menu_by_nombre(), crear_tipo_menu(), modificar_tipo_menu(), create(), _form_data(), update()

### Community 52 - "Menu Tipos Validar"
Cohesion: 0.17
Nodes (6): validar_tipo_menu(), test_validar_tipo_menu_datos_validos(), test_validar_tipo_menu_estado_invalido(), test_validar_tipo_menu_inactivo(), test_validar_tipo_menu_nombre_demasiado_largo(), test_validar_tipo_menu_nombre_vacio()

### Community 53 - "Personal Import Importacion"
Cohesion: 0.26
Nodes (5): _archivo_csv(), _crear_catalogos(), test_importacion_completa_exitosa(), test_importacion_descarta_sector_de_residente(), test_importacion_parcial_reporta_cada_rechazo()

### Community 54 - "Sectores Queries Services"
Cohesion: 0.18
Nodes (5): tiene_asociaciones(), tiene_jefes_activos(), evaluar_retiro(), retirar_sector(), delete()

### Community 55 - "Conftest Headers Bearer"
Cohesion: 0.22
Nodes (4): app(), bearer_headers(), headers(), password_hash_api()

### Community 56 - "Cupos Validators Validar"
Cohesion: 0.24
Nodes (4): _filtro_id(), _id_valido(), validar_cupo(), validar_filtros_api()

### Community 57 - "Sectores Services Validators"
Cohesion: 0.20
Nodes (5): crear_sector(), _hay_jefes_nuevos(), modificar_sector(), validar_ids_jefes(), validar_sector()

### Community 58 - "Users Validators Validar"
Cohesion: 0.31
Nodes (4): _id_positivo(), _texto(), validar_alta_usuario(), validar_modificacion_usuario()

### Community 59 - "Tipos Menu Validators"
Cohesion: 0.25
Nodes (3): _entero_positivo(), validar_filtros_listado(), test_validar_filtros_listado()

### Community 60 - "Api Decorators Required"
Cohesion: 0.25
Nodes (6): autenticar_peticion_api(), decorate(), token_required(), wrapped(), register_hooks(), check_web_authentication()

### Community 61 - "Controllers Sectores Get"
Cohesion: 0.25
Nodes (4): confirm_delete(), edit(), _get_sector_or_404(), index()

### Community 62 - "Static Layout Aplicartema"
Cohesion: 0.31
Nodes (4): guardarPreferencia(), isSidebarHidden(), setSidebarHidden(), syncDesktopToggle()

### Community 63 - "Mantenimiento Configuracion Services"
Cohesion: 0.25
Nodes (4): estado_mantenimiento(), es_ruta_bloqueable(), bloquear_api_en_mantenimiento(), test_rutas_bloqueables()

### Community 64 - "Pedidos Services Obtener"
Cohesion: 0.25
Nodes (4): obtener_personal_por_ids(), _obtener_personal_valido(), _obtener_sector(), _rechazar()

### Community 65 - "Sectores Validators Activo"
Cohesion: 0.29
Nodes (3): _entero_positivo(), validar_filtros_listado(), test_filtro_activo_distingue_sectores()

### Community 66 - "Tipos Menu Queries"
Cohesion: 0.29
Nodes (4): contar_personal_asociado(), contar_solicitudes_asociadas(), tiene_asociaciones(), evaluar_retiro()

### Community 67 - "Menu Tipos Controllers"
Cohesion: 0.25
Nodes (4): get_tipo_menu_by_id(), obtener_tipo_menu(), confirm_delete(), _get_tipo_menu_or_404()

### Community 68 - "Api Seguridad 103"
Cohesion: 0.25
Nodes (4): _rutas_api(), test_api_siempre_responde_json_y_no_expone_formularios(), test_cookie_administrativa_no_autentica_la_api(), test_toda_la_api_exige_bearer_antes_de_procesar_datos()

### Community 69 - "Sectores Api Validators"
Cohesion: 0.29
Nodes (3): validar_filtros_api(), index(), show()

### Community 70 - "Api Seguridad Configuracion"
Cohesion: 0.33
Nodes (3): actualizar_configuracion(), test_mantenimiento_exige_token_antes_del_bloqueo(), test_paginacion_configurada_se_aplica_a_consultas_api()

### Community 71 - "Pedidos Queries Cupos"
Cohesion: 0.33
Nodes (3): bloquear_cupos(), obtener_comidas_por_nombre(), _obtener_comidas_y_cupos()

### Community 72 - "Sectores Queries Get"
Cohesion: 0.33
Nodes (3): get_jefes_en_otro_sector(), get_users_by_ids(), _validar_jefes()

### Community 73 - "Sql Seed Pgadmin"
Cohesion: 0.33
Nodes (3): app_sql(), carga_sql(), cargar()

### Community 85 - "Etapa1 Trabajo Integrador"
Cohesion: 0.50
Nodes (4): API REST para interfaces operativas de Vue.js con Autenticación Bearer, Gestión de Cupos: Clasificación Automática Regular / Excepción, Especificación Trabajo Integrador 2026: Sistema Servicio de Alimentación, Roles del Sistema: Administrador, Jefe de Servicio, Alimentación, Comedor

## Knowledge Gaps
- **16 isolated node(s):** `web`, `CLAUDE.md: Reglas de Trabajo y Entorno de Pruebas`, `Root README: Sistema de Gestión Hospital Sor María Ludovica`, `Guía de Demostración para Evaluación`, `Template Jinja: templates/error.html` (+11 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 867 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **49 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `roles_required()` connect `Pedidos Api Services` to `Entregas Validators Services`, `Resumenes Api Services`, `Sectores Api Validators`, `Auth Exceptions Users`, `Api Personal Validators`, `Auth Services Api`, `Configuracion Api Services`, `Cupos Api Services`, `Authorizations Api Get`, `Comidas Autorizadas Api`, `Personal Api Auth`, `Api Decorators Required`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `BaseModel` (e.g. with `seed_database()` and `app()`) actually correct?**
  _`BaseModel` has 4 INFERRED edges - model-reasoned connections that need verification._
- **What connects `web`, `CLAUDE.md: Reglas de Trabajo y Entorno de Pruebas`, `Root README: Sistema de Gestión Hospital Sor María Ludovica` to the rest of the system?**
  _16 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Models Queries Database` be split into smaller, more focused modules?**
  _Cohesion score 0.07403508771929825 - nodes in this community are weakly interconnected._
- **Why does `Sector` connect `Queries Models Api` to `Models Queries Database`, `Entregas Validators Services`, `Pedidos Api Put`, `Authorizations Queries Autorizacion`, `Auth Exceptions Users`, `Sectores Rol Seed`, `Sectores Queries Get`, `Users Queries Services`, `Cupos Api Cupo`, `Users Controllers Decorators`, `Sql Seed Pgadmin`, `Personal Queries Menu`, `Personal Import Importacion`, `Services Cupos Sectores`, `Jefes Sectores Sector`, `Seed Integral Altas`, `Sectores Services Validators`, `Personal Import Pantalla`?**
  _High betweenness centrality (0.034) - this node is a cross-community bridge._
- **Are the 28 inferred relationships involving `Sector` (e.g. with `listar_personal()` and `get_jefes_en_otro_sector()`) actually correct?**
  _`Sector` has 28 INFERRED edges - model-reasoned connections that need verification._
- **Should `Entregas Validators Services` be split into smaller, more focused modules?**
  _Cohesion score 0.050595238095238096 - nodes in this community are weakly interconnected._