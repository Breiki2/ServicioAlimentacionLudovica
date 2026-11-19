# Ampliaciones de la API — filtros, indicadores y exportación de Reportes

## GET /api/summaries/reports

- **Rol:** Servicio de Alimentación, con token Bearer vigente. No admite sesión Jinja como autenticación.
- **Entrada:** `fecha_desde`, `fecha_hasta` (rango inclusivo, `AAAA-MM-DD`), `sector_id`, `tipo_comida_id`, `tipo_menu_id`, `estado` (`confirmado`, `autorizado`, `rechazado`) y `condicion` (`todas`, `regular`, `excepcion`). Los filtros son opcionales en JSON y se combinan sobre las mismas solicitudes. Omitir estado consulta todos los estados; condición predeterminada: `todas`.
- **Agrupamiento:** opcional `agrupamiento=dia|semana|mes|sector|comida|tipo_menu`. Las semanas comienzan el lunes y los meses el día 1. No acepta paginación.
- **Salida JSON:** `pedidas`, `autorizadas`, `entregadas`. Con agrupamiento agrega `agrupamiento` y `grupos`, con `grupo` (identificador o fecha ISO de inicio), `etiqueta` y los tres totales. Las etiquetas de fecha se presentan como `dd/mm/aaaa`. Sin datos devuelve totales cero y grupos vacíos.
- **Salida CSV:** `formato=csv`, con rango cerrado obligatorio, devuelve el resultado completo como archivo UTF-8 con BOM. Columnas: `Grupo,Pedidas,Autorizadas,Entregadas`. Cada fila equivale a un grupo del JSON, usando la misma etiqueta; sin agrupamiento exporta una fila `Total del período`. Un resultado agrupado vacío contiene solo cabecera. Las etiquetas que podrían ser fórmulas se prefijan con apóstrofo.
- **Reglas:** los agregados se calculan en el backend; se excluyen pedidos y solicitudes eliminados. El estado corresponde al pedido. La condición se toma de la solicitud histórica (`false` regular, `true` excepción); los residentes sin condición (`NULL`) solo se incluyen con `todas`, sin clasificarlos como regulares. Se cuenta únicamente la última decisión de autorización por solicitud. Los nombres de grupos pueden corresponder a catálogos históricos/inactivos.
- **Errores:** 400 JSON con `errores` por campo ante fechas, rango, identificadores, estado, condición, agrupamiento o formato inválidos; 401 sin token vigente antes de validar filtros; 403 para otros roles; 503 en mantenimiento. No requiere cambios de esquema.

Ejemplo: `/api/summaries/reports?fecha_desde=2026-11-01&fecha_hasta=2026-11-30&estado=autorizado&condicion=excepcion&agrupamiento=sector`. Agregar `formato=csv` conserva el mismo conjunto de datos.

## GET /api/summaries/indicators

- **Rol y entrada:** Servicio de Alimentación con Bearer. Mismos filtros que `/summaries/reports`; se respeta el estado y la condición del conjunto filtrado. Sin agrupamiento devuelve los totales del período. Acepta uno o más criterios separados por comas, en el orden deseado, entre `dia`, `semana`, `mes`, `sector`, `comida` y `tipo_menu`. No se aceptan criterios repetidos.
- **Grupos:** con un criterio, `grupo` conserva el identificador o fecha ISO y `etiqueta` conserva el nombre o la fecha legible. Con varios, `grupo` es un arreglo de identificadores o fechas ISO en el orden solicitado y `etiqueta` combina los nombres o fechas con ` - `. Cada fila agrega las solicitudes que coinciden en todos los criterios de ese grupo.
- **Salida JSON:** `pedidas`, `regulares`, `excepciones`, `sin_condicion`, `autorizadas`, `entregadas`, `diferencia_pedidas_autorizadas` y `diferencia_autorizadas_entregadas`. Son cantidades de comidas nominadas, no cantidad de pedidos. Los tres campos de condición suman el total pedido. Las diferencias se calculan en el servidor como pedidas menos autorizadas y autorizadas menos entregadas, sin modificar ni limitar las cantidades originales. Sin datos se devuelven ocho ceros y, si se solicitó agrupamiento, `grupos: []`.
- **Residentes:** los almuerzos generados por Alimentación ya pertenecen al sector del pedido Residentes y guardan condición NULL. Se cuentan en `sin_condicion`, sin consumir ni recalcular cupos. La etiqueta del sector se presenta como `Residentes` independientemente de su capitalización; no se traslada a ese grupo al personal que un Jefe pidió desde otro sector. Cambios posteriores de tipo, menú o sector en la ficha de la persona no modifican la agrupación ni la condición histórica.
- **Salida CSV:** `formato=csv` exige rango cerrado. Columnas: `Grupo,Pedidas,Pedidas regulares,Pedidas por excepción,Pedidas sin condición,Autorizadas,Entregadas,Pedidas − autorizadas,Autorizadas − entregadas`. Coincide con las filas del JSON; con agrupamiento vacío exporta solo cabecera. Se mantienen BOM, neutralización de fórmulas y ausencia de paginación. No cambia las columnas de los CSV anteriores de `/summaries/reports`.
- **Errores:** 400 por filtros, rango, agrupamiento o formato inválidos; 401 sin token vigente; 403 para otros roles; 503 en mantenimiento. Autenticación y rol se verifican antes de los filtros. No requiere migración ni cambios en las fichas o pedidos.

Ejemplo: `/api/summaries/indicators?fecha_desde=2026-11-01&fecha_hasta=2026-11-30&agrupamiento=semana,sector,comida&formato=csv`.

La interfaz muestra ocho indicadores y una tabla de totales por los criterios elegidos. La lista de criterios permite agregarlos, quitarlos y reordenarlos. Los filtros y la agrupación nuevos se confirman con Aplicar filtros o Aplicar cambios. El pie de la tabla usa los totales enviados por el backend y el CSV usa los criterios y filtros ya aplicados. Las semanas se identifican por el lunes inicial y los meses por su día 1, incluso al cruzar de año.

## Cambios de los resúmenes existentes

`GET /api/summaries/requests`, `/authorizations` y `/deliveries` también aceptan `estado` y `condicion`, aplicados por la misma consulta de dominio. Mantienen sus roles, alcance de sector del Jefe y campos originales. Se incorpora CSV con los mismos filtros y agrupamientos; exportar es exclusivo de Servicio de Alimentación y exige rango cerrado.

La exportación histórica de `/summaries/authorizations` con `agrupamiento=sector_comida_menu` (o CSV sin agrupamiento) conserva su contrato de totales autorizados documentado en [api-exportaciones-autorizacion.md](api-exportaciones-autorizacion.md). Reportes utiliza `/summaries/reports` para comparar los tres totales.

## Uso en el portal

Editar filtros no ejecuta consultas. Aplicar filtros actualiza conjuntamente los gráficos y sus tablas; ante un rango inválido se informa junto a las fechas y se conservan los resultados previos. Cada gráfico permite exportar su tabla, usando los filtros de la última consulta aplicada, incluso si el formulario tiene cambios pendientes. Durante una carga/exportación se bloquean acciones concurrentes. Borrar filtros restaura el período inicial y todos los estados/condiciones.

Durante una descarga se informa «Generando archivo CSV…». Si falla por un error del servidor o de red, se conservan las tablas y gráficos y se muestra un aviso con foco y botón «Reintentar exportación». El reintento conserva el tipo de reporte, la agrupación y los filtros aplicados del intento fallido. Iniciar una nueva consulta válida descarta el aviso y el intento anterior. El inicio de sesión y el mantenimiento conservan su tratamiento global de 401 y 503.

Esta ampliación cubre filtros, indicadores y las combinaciones de seis criterios de agrupación. La agrupación de la tabla es independiente del período de la gráfica de evolución. Borrar filtros restablece ambas a Día. Los cuatro gráficos y su exportación CSV conservan los tres totales.
