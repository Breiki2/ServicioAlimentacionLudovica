# **Etapa 2**

**ENTREGA 20/11/2026**

Durante la segunda etapa se desarrollará la aplicación web que utilizarán los tres roles operativos del sistema:

* Jefe de Servicio.  
* Servicio de Alimentación.  
* Sector Comedor.

La aplicación deberá desarrollarse utilizando [Vue.js](http://Vue.js) 3 y consumirá exclusivamente la API del sistema implementada durante la primera etapa, con las ampliaciones necesarias descriptas en esta etapa. Los usuarios con rol Administrador continuarán utilizando la aplicación privada desarrollada en Flask.

Se deberá implementar una única aplicación frontend, con diferentes vistas, rutas y funcionalidades según el rol del usuario autenticado. En los requisitos técnicos, esta aplicación se denomina aplicación pública o portal.

Todos los módulos de esta etapa deberán respetar las reglas de negocio y los permisos ya implementados en la API. Las validaciones de la interfaz mejoran la experiencia de uso, pero no reemplazan las del backend. Cuando un módulo necesite un dato o una operación que la API no ofrece, el grupo deberá incorporar el endpoint correspondiente, documentarlo en la sección Ampliaciones de la API y protegerlo con los mismos criterios de autenticación y permisos.

## **Arquitectura de la aplicación frontend**

### **Descripción**

Definir la estructura base de la aplicación Vue.js: organización del proyecto, ruteo, manejo del estado y comunicación con la API.

### **Requerimientos funcionales**

* Crear el proyecto con Vite y Vue.js 3\.  
* Utilizar Vue Router para definir las rutas de cada módulo. Cada ruta deberá declarar los roles que pueden acceder a ella.  
* Centralizar las llamadas a la API en un único cliente HTTP que:  
  * Agregue el token en el header Authorization (Bearer) de cada solicitud.  
  * Tome la URL base de la API desde una variable de entorno, sin valores fijos en el código.  
  * Interprete los códigos de error de la API de forma uniforme, según lo definido en Manejo de errores y validaciones.  
* Organizar el código por módulo (carga de pedidos, autorización, entrega y reportes), separando vistas, componentes reutilizables y servicios de acceso a la API.

### **Notas**

* La elección de la librería de componentes visuales o del framework CSS es libre (por ejemplo Vuetify, PrimeVue, Bootstrap o Tailwind CSS), siempre que se cumplan los requerimientos de diseño responsive y de modo kiosco.  
* La aplicación deberá poder compilarse para producción y desplegarse en el entorno de prueba provisto por la cátedra.

## **Login y manejo de sesión**

### **Descripción**

Implementar la autenticación de la aplicación web contra la API, utilizando los endpoints POST /api/auth/login, POST /api/auth/logout, GET /api/auth/me y un nuevo endpoint POST /api/auth/google para el inicio de sesión con Google (ver Ampliaciones de la API).

### **Requerimientos funcionales**

* Formulario de login con email y contraseña.  
* Permitir iniciar sesión con una cuenta de Google como alternativa al email y la contraseña, mediante un botón "Iniciar sesión con Google" en el formulario de login (Google Identity Services).  
* Enviar el token de identidad (ID token) que devuelve Google al endpoint POST /api/auth/google, que lo valida y devuelve el mismo token de acceso que el login con email y contraseña.  
* Permitir el ingreso con Google solo si el email de la cuenta corresponde a un usuario registrado, activo y con rol Jefe de Servicio, Servicio de Alimentación o Sector Comedor. Si no existe, informar que debe solicitar el alta al Administrador.  
* Al iniciar sesión, guardar el token recibido y obtener los datos del usuario con GET /api/auth/me.  
* Redirigir a cada usuario a la pantalla inicial de su rol:  
  * Jefe de Servicio: carga de pedidos de su sector.  
  * Servicio de Alimentación: pedidos pendientes de autorización del día.  
  * Sector Comedor: pantalla de búsqueda del modo kiosco.  
* Impedir el acceso a la aplicación web a usuarios con rol Administrador y a usuarios bloqueados, mostrando un mensaje claro.  
* Proteger todas las rutas, salvo el login, con guards de navegación que verifiquen que exista una sesión y que el rol del usuario tenga acceso a la ruta. Si no tiene acceso, mostrar una página de acceso denegado.  
* Ante una respuesta 401 de la API (token ausente, inválido o expirado), cerrar la sesión local y redirigir al login, conservando la ruta a la que se intentaba acceder para volver a ella después de autenticarse.  
* Implementar el cierre de sesión con POST /api/auth/logout, eliminando el token y los datos del usuario almacenados en el cliente.

### **Notas**

* El token nunca deberá incluirse en la URL ni mostrarse en pantalla o en la consola del navegador.  
* El grupo deberá justificar dónde almacena el token (memoria, sessionStorage, localStorage o cookie) y qué riesgos implica cada opción.  
* En las tablets del Sector Comedor la sesión puede permanecer abierta durante todo un turno. El tiempo de expiración del token deberá definirse teniendo en cuenta ese uso.  
* El backend deberá verificar el ID token de Google (firma, emisor, audiencia igual al Client ID de la aplicación y vencimiento) antes de emitir el token de acceso. Nunca deberá confiar en un email enviado directamente por el cliente.  
* El login con Google no crea usuarios: las cuentas siguen siendo dadas de alta por el Administrador desde la aplicación privada.  
* El Client ID de Google se configurará mediante variables de entorno, y el grupo deberá registrar en Google Cloud Console los orígenes autorizados (entorno local y servidor de la cátedra).  
* Puede utilizarse una librería para verificar el ID token (por ejemplo, google-auth), pero la emisión del token de acceso y el manejo de la sesión seguirán siendo una implementación propia, según los requisitos técnicos.  
* Google Identity Services solo admite orígenes servidos por HTTPS, salvo localhost, por lo que el login con Google deberá probarse en un entorno con HTTPS.

### **Permisos**

* Podrán iniciar sesión los usuarios activos con rol Jefe de Servicio, Servicio de Alimentación o Sector Comedor, tanto con email y contraseña como con su cuenta de Google.

## **Layout y navegación**

### **Descripción**

Implementar un layout base para las vistas de la aplicación web, con el mismo criterio que el de la aplicación privada: los elementos comunes se definen una sola vez y cada módulo reemplaza únicamente el contenido central.

### **Requerimientos funcionales**

* Menú de navegación que muestre solo las opciones habilitadas para el rol del usuario autenticado y que indique visualmente la sección activa.  
* Barra superior con nombre o logo de la aplicación, nombre y apellido del usuario, su rol y, para el Jefe de Servicio, el sector asociado. Deberá incluir la opción de cerrar sesión.  
* Mecanismo común para mostrar mensajes de información, confirmación, advertencia y error.  
* Indicadores de carga mientras se espera la respuesta de la API, y mensajes de estado vacío cuando una consulta no devuelve resultados.  
* En pantallas chicas, el menú deberá colapsarse en un menú desplegable o en una barra inferior.  
* La vista del Sector Comedor utilizará un layout propio de modo kiosco, sin menú lateral, descripto en el Módulo de Entrega de pedidos.

### **Notas**

* Ocultar opciones del menú no reemplaza el control de permisos de la API ni los guards de las rutas.

## **Manejo de errores y validaciones**

### **Descripción**

Definir un criterio común para validar los datos en la interfaz y para mostrar los errores devueltos por la API en todos los módulos.

### **Requerimientos funcionales**

* Validar en el cliente, antes de enviar cada formulario, los campos requeridos, los formatos (DNI, fechas y correo electrónico) y los rangos, mostrando el mensaje junto a cada campo.  
* Mostrar los errores de la API según su código de estado:  
  * 400: mostrar el detalle de los datos inválidos junto a los campos correspondientes, cuando la API lo informe.  
  * 401: cerrar la sesión y redirigir al login.  
  * 403: informar que el usuario no tiene permisos para realizar la operación.  
  * 404: informar que el recurso no existe o fue eliminado.  
  * 409: informar el conflicto (por ejemplo, pedido ya autorizado o comida ya entregada) y recargar los datos afectados.  
  * 503: mostrar la pantalla de mantenimiento.  
  * Errores de red o 500: mostrar un mensaje genérico y permitir reintentar la operación.  
* Pedir confirmación antes de las operaciones que no se pueden deshacer: eliminar un pedido, rechazar un pedido, confirmar una autorización y confirmar una entrega.  
* Evitar envíos duplicados deshabilitando los botones de acción mientras la solicitud está en curso.

## **Módulo de Carga de Pedidos**

### **Descripción**

Permitirá a un Jefe de Servicio autenticado registrar, consultar y modificar los pedidos de comidas correspondientes a su sector, y gestionar el listado de personal a su cargo.

### **Requerimientos funcionales**

* Personal del sector y residentes:  
  * Al ingresar, listar todas las personas activas asignadas a su sector, para que de forma ágil les asigne la comida correspondiente.  
  * Agregar, editar o eliminar ficha de una persona y asignarlo a su sector. Aplica solo a personas de tipo Personal Fijo, con los datos y validaciones definidos en la primera etapa.  
  * Buscar entre el listado de residentes por nombre/apellido o DNI para asignarle la comida correspondiente. Al confirmar, el sistema validará que esa persona no tenga ya asignada la misma comida en la misma fecha por otro sector. Los residentes no se crean ni se modifican desde este módulo: su alta y modificación quedan a cargo del Servicio de Alimentación.  
* Selección de comidas:  
  * Seleccionar desayuno, almuerzo, merienda y cena de forma independiente para cada persona.  
  * Mostrar el tipo de menú de cada persona, precargado desde su ficha de Personal. El Jefe de Servicio no lo modifica en el pedido: si es incorrecto, deberá corregir la ficha de la persona.  
  * Permitir acciones masivas, como seleccionar una comida para todas las personas listadas o todas las comidas para una persona.  
* Periodicidad:  
  * Realizar pedidos de comida en forma diaria, semanal o mensual. Es decir, que en una misma acción se pueda realizar el pedido de comida para el día siguiente, o bien para toda la semana o incluso todo el mes. Esto se da porque hay sectores que tienen poco movimiento de personal y se repiten las asignaciones de viandas a lo largo de la semana/mes.  
  * En las cargas semanales o mensuales, la selección se aplica a cada día del período, con la posibilidad de excluir días puntuales (por ejemplo, francos o fines de semana).  
  * Cada sector tiene un único pedido por fecha, que agrupa las cuatro comidas. Una carga semanal o mensual genera un pedido por cada día del período. Si alguno de esos días ya tiene pedido, la carga no se registra y la interfaz ofrece abrir el pedido existente para editarlo.  
  * Mostrar el detalle por día antes de confirmar, para que el Jefe de Servicio vea qué solicitudes se van a registrar.  
* Cupos y totales:  
  * Visualizar el cupo asignado a su sector para cada tipo de comida.  
  * Visualizar, mientras se realiza la carga, los totales por comida y tipo de menú, y cuántas solicitudes quedan dentro del cupo (Regular) y cuántas lo exceden (Excepción).  
  * Identificar visualmente qué personas quedan como Excepción. La condición definitiva la calcula el backend al registrar el pedido, y la interfaz deberá mostrar la que devuelve la API.  
  * Las solicitudes se consideran regulares en el orden en que se incorporan al pedido, hasta completar el cupo de cada comida; las siguientes quedan como Excepción (ver Ampliaciones de la API).  
* Consulta de pedidos:  
  * Consultar las solicitudes actuales y anteriores del sector, con filtros por rango de fechas, tipo de comida, tipo de menú y estado.  
  * Mostrar el detalle de cada pedido: personas, comidas, tipo de menú y condición Regular o Excepción. Si el pedido ya fue revisado, mostrar también lo autorizado como dato de solo lectura, separado de lo pedido, y el motivo si fue rechazado.  
  * Modificar o eliminar un pedido únicamente mientras se encuentre en estado confirmado y antes de su horario de corte.

### **Notas**

* El sector siempre lo determina la API a partir del usuario autenticado. La interfaz no deberá permitir elegir otro sector.  
* Cuando un sector tenga más de un Jefe de Servicio, todos ven y gestionan los mismos pedidos. Si ya existe el pedido de una fecha, se modifica ese pedido en lugar de crear otro. Si la API rechaza una carga porque alguna fecha ya tiene pedido (409), la interfaz deberá informar esas fechas y ofrecer editar el pedido existente.  
* No se podrán incorporar personas inactivas ni personas de tipo Personal Fijo de otro sector.  
* Los cambios posteriores en el cupo o en la ficha de una persona no modifican los pedidos ya registrados.  
* Los pedidos de una fecha solo pueden cargarse, modificarse o eliminarse hasta el horario de corte, que es la hora del día anterior configurada en Ajustes del sistema (ver Ampliaciones de la API). No se pueden cargar pedidos para fechas pasadas. La interfaz deberá mostrar el horario de corte y no ofrecer fechas cuyo corte ya pasó.  
* El almuerzo de los residentes lo genera el Servicio de Alimentación para todos ellos (ver Módulo de Autorización). Por eso, el Jefe de Servicio normalmente solicita para los residentes las demás comidas, como la cena. Si carga el almuerzo de un residente que ya lo tiene generado, la API lo rechaza (409).

### **Permisos**

* Solamente los usuarios con rol Jefe de Servicio podrán acceder a este módulo, limitado a su propio sector.

### **Endpoints sugeridos**

* GET /api/auth/me, GET /api/sectors/{sector\_id}/personnel y GET /api/personnel para listar y buscar personal.  
* POST, PUT y DELETE /api/personnel para gestionar las fichas del personal del sector.  
* GET /api/quotas y GET /api/menu-types.  
* GET, POST, PUT y DELETE /api/requests, y GET /api/summaries/requests.

## **Módulo de Autorización**

### **Descripción**

Permitirá al personal del Servicio de Alimentación autenticado consultar los pedidos realizados por todos los sectores, autorizar o no autorizar cada solicitud nominada, rechazar pedidos completos y administrar los cupos.

### **Requerimientos funcionales**

* Consulta de pedidos:  
  * Consultar pedidos mediante vistas diarias y semanales, con navegación entre períodos.  
  * Consultar únicamente los períodos que tengan pedidos registrados, por ejemplo marcando en el calendario los días con datos.  
  * Filtrar por sector, tipo de comida, tipo de menú, condición (Regular o Excepción) y estado.  
  * Identificar claramente los pedidos pendientes de autorización (estado confirmado).  
* Autorización:  
  * Mostrar el detalle del pedido por persona y comida, con el tipo de menú y la condición Regular o Excepción de cada solicitud.  
  * Autorizar o no autorizar cada solicitud de manera individual.  
  * Realizar autorizaciones masivas para agilizar la operatoria. Esto es, autorizar distintos tipos de comida a muchas personas en la misma acción, sin necesidad de ir una por una. Se sugieren accesos rápidos como autorizar todas las solicitudes regulares o autorizar el pedido completo.  
  * Mostrar, antes de confirmar, los totales pedidos y los que quedarían autorizados.  
  * Rechazar un pedido completo, indicando el motivo del rechazo, que es obligatorio.  
  * Corregir la autorización de un pedido ya autorizado, en las condiciones indicadas en las Notas.  
* Visualizar las cantidades pedidas y autorizadas por separado.  
* Visualizar totales por sector, fecha, comida y tipo de menú.  
* Gestionar los cupos de comidas por sector: listar, crear y modificar el cupo de cada sector y tipo de comida.  
* Generar en una sola acción el almuerzo autorizado de todos los residentes activos para una fecha o un rango de fechas, con la posibilidad de excluir personas puntuales. Estos almuerzos no consumen cupos de los sectores.  
* Consultar períodos anteriores en modo de solo lectura.  
* Exportar listados a formato CSV, respetando los filtros aplicados:  
  * Listado detalle de personas autorizadas: apellido y nombre, DNI, sector, desayuno, almuerzo, merienda, cena y tipo de menú (general, vegetariano o celíaco).  
  * Listado con totales por sector, detallando la cantidad de viandas por comida y tipo de menú.

### **Notas**

* Las cantidades pedidas no deberán sobrescribirse cuando se modifiquen las cantidades autorizadas. Ej: si el Sector X solicitó 14 viandas y se le autorizaron solo 12, ambos valores deben quedar almacenados independientemente y mostrarse por separado.  
* Las cantidades autorizadas se calculan a partir de las solicitudes nominadas autorizadas. La interfaz no permitirá cargar totales a mano.  
* Se considera período anterior todo día previo a la fecha actual. En esos días no se podrán autorizar ni rechazar pedidos.  
* Una autorización puede corregirse mientras el pedido sea de la fecha actual o de una fecha futura y ninguna de sus comidas se haya entregado. Cada corrección conserva las cantidades pedidas y queda registrada con el usuario, la fecha y la hora.  
* Si el pedido cambió mientras se revisaba, porque otro usuario del Servicio de Alimentación lo rechazó o el Jefe de Servicio lo modificó, la API responderá con 409\. La interfaz deberá informarlo y recargar el pedido.

### **Permisos**

* Solamente los usuarios con rol Servicio de Alimentación podrán acceder a este módulo.

### **Endpoints sugeridos**

* GET /api/authorizations, GET y PUT /api/authorizations/{request\_id}, y POST /api/authorizations/{request\_id}/reject.  
* GET, POST y PUT /api/quotas, GET /api/sectors y GET /api/menu-types.  
* GET /api/summaries/authorizations.  
* POST /api/resident-lunches, para generar los almuerzos de los residentes (ver Ampliaciones de la API).  
* PUT /api/authorizations/{request\_id} y POST /api/authorizations/{request\_id}/reject con los cambios sobre corrección, días anteriores y motivo de rechazo descriptos en Ampliaciones de la API.  
* GET /api/authorized-meals y GET /api/summaries/authorizations con el parámetro formato=csv, para las exportaciones (ver Ampliaciones de la API).  
* GET /api/authorization-dates, para marcar en el calendario los días con pedidos (ver Ampliaciones de la API).

## **Módulo de Entrega de pedidos**

### **Descripción**

Permitirá a un usuario del Sector Comedor autenticado consultar las comidas autorizadas y registrar las entregas realizadas. Deberá diseñarse especialmente para su utilización en una tablet y ofrecer una modalidad de interacción tipo kiosco.

### **Modo kiosco**

Se denomina modo kiosco a una interfaz pensada para que un usuario la opere de pie, en una tablet y solo con el tacto, realizando siempre la misma tarea de forma rápida y sin distracciones. En este sistema se aplica únicamente a la vista del Sector Comedor.

Se espera que la vista cumpla con lo siguiente:

* Pantalla y navegación:  
  * Ocupar toda la pantalla, sin menú lateral, barra de navegación ni opciones ajenas a la entrega de comidas.  
  * Presentar un flujo lineal y siempre igual: buscar a la persona, revisar sus comidas autorizadas y confirmar la entrega.  
  * Ofrecer un acceso discreto, por ejemplo un ícono en una esquina, para consultar las entregas del turno, ver los totales del día y cerrar sesión.  
* Controles táctiles:  
  * Botones y áreas de toque de al menos 48 x 48 píxeles, con separación suficiente para evitar toques accidentales.  
  * Textos legibles a un brazo de distancia. El DNI, el nombre de la persona y sus comidas autorizadas deberán ser los elementos más destacados.  
  * No depender de interacciones que requieran precisión, como pasar el mouse por encima de un elemento, menús desplegables pequeños o doble clic.  
* Teclado numérico en pantalla:  
  * Mostrar un teclado propio con los dígitos del 0 al 9, una tecla para borrar el último dígito, otra para limpiar el campo y otra para buscar. ( idealmente evitar que se abra el teclado del sistema operativo de la tablet al tocar el campo de DNI.)  
  * Validar mientras se escribe que el DNI contenga solo números y tenga una longitud válida.  
* Información a la vista:  
  * Mostrar en forma destacada la comida en curso (desayuno, almuerzo, merienda o cena), determinada por la hora y los horarios configurados, con la posibilidad de cambiarla manualmente.  
  * Indicar el estado de cada comida con color, ícono y texto a la vez (autorizada pendiente, entregada o no autorizada), para que se distinga aunque no se perciban los colores.  
  * Mostrar un mensaje claro de confirmación al registrar la entrega, o de error si no pudo registrarse.  
* Vuelta al inicio:  
  * Volver automáticamente a la pantalla de búsqueda pocos segundos después de confirmar una entrega.  
  * Volver a la pantalla de búsqueda, descartando la operación en curso, luego de un tiempo sin actividad (por ejemplo, 60 segundos), para que la persona siguiente no vea los datos de la anterior.  
* Uso continuo:  
  * Mantener la sesión del usuario del Sector Comedor durante todo el turno, sin pedir el login en cada operación.  
  * Informar en pantalla si se pierde la conexión con la API, en lugar de quedar sin respuesta.(por ejemplo, implementando en la API un healthCheck)

Ejemplo:

![][image1]

\* Es ilustrativo, cada grupo tiene la libertad de aplicar su diseño.

### **Requerimientos funcionales**

* Implementar la vista en modo kiosco, según lo descripto en el apartado Modo kiosco.  
* Búsqueda:  
  * Buscar una o varias personas mediante DNI y, como alternativa, por nombre o apellido.  
  * Agregar varias personas a una misma operación de retiro.  
  * Buscar por sector para listar las personas de ese sector con comidas autorizadas pendientes y seleccionar varias en una misma operación, para agilizar el caso en que una persona retira las viandas de su sector.  
* Consultar si cada persona está autorizada para desayuno, almuerzo, merienda o cena en la fecha actual, y si esa comida ya fue entregada.  
* Visualizar el tipo de menú autorizado.  
* Distinguir con claridad, mediante color e ícono, las comidas autorizadas pendientes, las ya entregadas y las no autorizadas.  
* Operación de retiro:  
  * Seleccionar las comidas a entregar de cada persona incluida.  
  * Cuando el retiro incluya varias personas, designar a un responsable del retiro, que podrá ser una de las personas incluidas o un tercero identificado por DNI y nombre.  
  * Mostrar un resumen antes de confirmar: personas, comidas, tipos de menú y responsable del retiro.  
  * Confirmar la entrega.  
* Registrar automáticamente:  
  * Fecha y hora.  
  * Usuario del Sector Comedor.  
  * Personas incluidas.  
  * Responsable del retiro.  
  * Comida entregada.  
  * Tipos de menú.  
* Consultar las entregas realizadas durante el turno (desayuno, almuerzo, merienda o cena).  
* Visualizar el total autorizado y entregado durante el día, por comida y tipo de menú.

### **Notas**

* La fecha, la hora y el usuario los registra el servidor. El tipo de menú entregado es el que figura en la autorización: la interfaz no lo envía ni permite cambiarlo.  
* No se podrá entregar dos veces la misma comida autorizada. Si la API responde con 409, la interfaz deberá indicar qué persona y qué comida ya fueron entregadas.  
* Solo podrán entregarse comidas autorizadas para la fecha actual.  
* La entrega siempre es nominal: cada comida entregada queda asociada a la persona autorizada, aunque la retire otra persona como responsable del retiro. No se registran entregas por cantidad o por sector sin identificar a cada persona.  
* La pantalla no deberá mostrar más datos personales que los necesarios para identificar a la persona.

### **Permisos**

* Solamente los usuarios con rol Sector Comedor podrán registrar entregas. El Servicio de Alimentación podrá consultarlas desde el módulo de Reportes y Estadísticas.

### **Endpoints sugeridos**

* GET /api/authorized-meals y GET /api/authorized-meals/{person\_id}.  
* GET y POST /api/deliveries, GET /api/deliveries/{delivery\_id} y GET /api/deliveries/summary.  
* POST /api/deliveries con los cambios sobre el tipo de menú y el responsable del retiro descriptos en Ampliaciones de la API.

## **Reportes y Estadísticas**

### **Descripción**

Implementar un módulo de reportes y estadísticas que permita al **Servicio de Alimentación** consultar información consolidada sobre los pedidos, autorizaciones y entregas de comidas.

La información deberá obtenerse mediante la API y presentarse mediante tablas, indicadores y gráficos.

### **Requerimientos funcionales**

* Permitir filtrar la información por:  
  * Rango de fechas.  
  * Sector o servicio.  
  * Tipo de comida: Desayuno\|Almuerzo \| Merienda \| Cena.  
  * Tipo de menú. General \| Vegetariano \| Celíaco   
  * Estado del pedido.  
  * Condición: Regular \| Excepción.  
* Mostrar, como mínimo, los siguientes indicadores:  
  * Cantidad total de comidas pedidas regulares y por excepción.  
  * Cantidad total de comidas autorizadas.  
  * Cantidad total de comidas entregadas.  
  * Diferencia entre cantidades pedidas y autorizadas.  
  * Diferencia entre cantidades autorizadas y entregadas.  
* Incluir reportes agrupados por:  
  * Día, semana o mes.  
  * Sector.  
  * Tipo de comida.  
  * Tipo de menú.  
* Incluir, como mínimo, los siguientes gráficos:  
  * Comparación entre comidas pedidas, autorizadas y entregadas.  
  * Distribución de comidas por sector.  
  * Distribución por tipo de menú (general, vegetariano, celíaco)  
  * Evolución de las cantidades durante el período seleccionado.  
* Mostrar tablas con el detalle de los datos utilizados en los gráficos.  
* Permitir exportar los resultados a formato CSV.  
* Los reportes deberán respetar los filtros seleccionados.

### **Notas**

* La librería de gráficos queda a criterio del grupo.  
* Los totales deberán calcularse en el backend. La interfaz no deberá descargar el detalle completo de un período para sumarlo en el navegador.  
* Los valores exportados a CSV deberán coincidir con los que se muestran en pantalla para los mismos filtros.  
* Los almuerzos de residentes generados por el Servicio de Alimentación se muestran agrupados como Residentes en los reportes por sector.

### **Permisos**

* Solamente los usuarios con rol Servicio de Alimentación podrán acceder a este módulo.

### **Endpoints sugeridos**

* GET /api/summaries/requests, GET /api/summaries/authorizations y GET /api/summaries/deliveries, con la separación entre regulares y excepciones descripta en Ampliaciones de la API.  
* GET /api/deliveries/summary.  
* GET /api/sectors y GET /api/menu-types para poblar los filtros.  
* El parámetro formato=csv de los endpoints de resumen, para exportar los resultados (ver Ampliaciones de la API).

## **Modo mantenimiento y configuración**

### **Descripción**

La aplicación web deberá respetar los parámetros generales definidos por el Administrador en la aplicación privada, en particular el modo mantenimiento.

### **Requerimientos funcionales**

* Al iniciar la aplicación, consultar GET /api/configuration para obtener los parámetros que necesita la interfaz, por ejemplo la cantidad de registros por página, los horarios de cada comida, el horario de corte de los pedidos y el estado de mantenimiento.  
* Cuando el sistema esté en modo mantenimiento, la API responderá con 503 y la aplicación mostrará una pantalla de mantenimiento con el mensaje configurado por el Administrador, sin permitir operar.  
* Al finalizar el mantenimiento, la aplicación deberá permitir volver a operar sin perder la sesión, si el token sigue vigente.

### **Notas**

* Los parámetros se obtienen de GET /api/configuration, que no requiere autenticación para que la pantalla de mantenimiento pueda mostrarse antes del login (ver Ampliaciones de la API). Si la aplicación privada todavía no permite configurarlos, el grupo deberá incorporarlos en el módulo Ajustes del sistema.

## **Diseño responsive y accesibilidad**

### **Requerimientos funcionales**

* Diseño mobile first: todas las pantallas deberán poder usarse en teléfonos móviles, tablets, notebooks y computadoras de escritorio, contemplando como mínimo las tres resoluciones definidas en los requisitos técnicos: menos de 767px (móviles), de 768px a 1024px (tablets) y más de 1025px (portátiles y escritorio).  
* Las tablas con muchas columnas deberán adaptarse en pantallas chicas, por ejemplo mostrándose como tarjetas o con desplazamiento horizontal dentro de la tabla.  
* El Módulo de Entrega de pedidos deberá optimizarse para tablets, tanto en orientación horizontal como vertical.  
* Los controles deberán tener un tamaño apto para uso táctil y un contraste de color suficiente, y todos los campos de formulario deberán tener su etiqueta.  
* Las fechas se mostrarán en formato dd/mm/aaaa y los textos de la interfaz estarán en español.

## **Ampliaciones de la API**

La API definida en la Etapa 1 no se reduce: se actualiza según sea necesario. Los endpoints nuevos o los cambios que requiera la aplicación web se documentan en esta sección, con el mismo formato que en la Etapa 1, y deberán implementarse con sus mismos criterios de autenticación, permisos y manejo de errores.

Endpoints sugeridos: la siguiente lista es una guía para que el/la estudiante pueda modificar lo definido o agregar en caso que se considere, según lo requiera la solución implementada.

### **Autenticación**

#### `POST /api/auth/google — iniciar sesión con una cuenta de Google.`

* Rol(es): no requiere autenticación previa, igual que POST /api/auth/login. Lo utilizan los usuarios de las tres interfaces operativas.  
* Entrada: el ID token devuelto por Google Identity Services, en el cuerpo de la solicitud en formato JSON.  
* Salida: el mismo token de acceso y los mismos datos del usuario que devuelve POST /api/auth/login.  
* Reglas de negocio: verificar la firma del ID token, el emisor (Google), que la audiencia coincida con el Client ID configurado y que no esté vencido; buscar al usuario por el email verificado de la cuenta de Google; permitir el ingreso solo a usuarios activos con rol Jefe de Servicio, Servicio de Alimentación o Sector Comedor; no crear usuarios automáticamente.  
* Errores: 400 si falta el ID token; 401 si el ID token es inválido o expiró; 403 si el email no corresponde a un usuario activo con un rol habilitado para la aplicación web.

### **Sectores y datos generales**

#### `GET /api/configuration — consultar parámetros generales necesarios para las interfaces.`

* Cambio sobre la Etapa 1: completa la Salida, que había quedado pendiente, y deja de requerir autenticación, para que la aplicación pueda mostrar la pantalla de mantenimiento antes del login.  
* Rol(es): cualquier usuario, autenticado o no.  
* Entrada: ninguna.  
* Salida: cantidad de registros por página; horario de inicio y fin de cada comida (desayuno, almuerzo, merienda y cena); horario de corte para cargar, modificar o eliminar pedidos, expresado como la hora límite del día anterior a la fecha del pedido; estado del modo mantenimiento (activo o inactivo) y el mensaje a mostrar mientras esté activo.  
* Reglas de negocio: los valores los administra el Administrador desde la aplicación privada, en Ajustes del sistema. No deberá devolver datos sensibles. Mientras el modo mantenimiento esté activo, todos los demás endpoints de la API responderán 503 con el mensaje configurado.  
* Errores: —

### **Personal**

#### `GET /api/personnel, GET /api/personnel/{person_id} y GET /api/sectors/{sector_id}/personnel — sector actual en lugar de asignación vigente.`

* Aclaración sobre la Etapa 1: el personal no tiene asignaciones con fecha. Donde la Etapa 1 dice que una persona tiene asignación vigente en el sector del Jefe de Servicio, debe entenderse que es de tipo Personal Fijo y su sector actual es el del Jefe, o que es de tipo Residente.  
* Cambio sobre la Etapa 1: se elimina el parámetro opcional fecha de GET /api/sectors/{sector\_id}/personnel, que siempre lista el personal activo cuyo sector actual es el indicado.

### **Pedidos de comidas**

#### `POST /api/requests y PUT /api/requests/{request_id} — validación de residentes entre sectores.`

* Cambio sobre la Etapa 1: además de la regla ya definida para la combinación persona, sector, fecha y tipo de comida, no deberá registrarse una solicitud para una persona de tipo Residente si esa persona ya tiene la misma comida en la misma fecha en un pedido de otro sector o en los almuerzos generados por el Servicio de Alimentación.  

* Errores adicionales: 409 si se da el caso anterior, indicando la persona, la fecha, la comida y el sector que ya la tiene asignada.
  
  #### `POST /api/requests — un pedido por sector y fecha.`

* Aclaración sobre la Etapa 1: cada sector tiene un único pedido por fecha, que agrupa las cuatro comidas. Una carga semanal o mensual crea un pedido por cada día del período.  

* Reglas de negocio: si alguno de los días del período ya tiene pedido para el sector, no se registra ningún día de la carga. Para agregar comidas o personas a un día que ya tiene pedido se usa PUT /api/requests/{request\_id}, mientras el pedido esté en estado confirmado. Dentro de un pedido se mantiene la regla de no repetir la combinación persona y tipo de comida.  

* Errores: 409 si alguna fecha ya tiene pedido, indicando cada fecha y el request\_id del pedido existente, para que la interfaz ofrezca editarlo.  

* Además, el error 400 de la Etapa 1 por persona sin asignación vigente en la fecha de la comida pasa a ser 400 si alguna persona está inactiva o es de tipo Personal Fijo de otro sector, ya que el personal no tiene asignaciones con fecha.
  
  #### `POST, PUT y DELETE /api/requests — horario de corte y fechas pasadas.`

* Cambio sobre la Etapa 1: no se pueden crear pedidos para fechas pasadas ni para fechas cuyo horario de corte ya pasó, y un pedido tampoco puede modificarse ni eliminarse una vez pasado su horario de corte.  

* Reglas de negocio: el horario de corte lo define el Administrador en Ajustes del sistema y se informa en GET /api/configuration. Por ejemplo, con un corte a las 18:00, el pedido del jueves puede cargarse, modificarse o eliminarse hasta el miércoles a las 18:00. En las cargas semanales o mensuales, si alguno de los días ya superó su horario de corte, no se registra ningún día de la carga. La validación se hace siempre en el servidor, con su propia hora.  

* Errores adicionales: 400 si alguna fecha ya pasó o superó su horario de corte, indicando cuáles.
  
  #### `POST y PUT /api/requests — criterio para determinar las excepciones.`

* Aclaración sobre la Etapa 1: para cada fecha y tipo de comida, las solicitudes se consideran regulares en el orden en que fueron incorporadas al pedido, hasta completar el cupo del sector; las siguientes quedan como excepción.  

* Reglas de negocio: al modificar un pedido, las solicitudes que se mantienen conservan su orden de incorporación y las nuevas se agregan al final. Si se quita una solicitud regular, la primera excepción de esa comida pasa a ser regular.

### **Autorización de pedidos**

#### `PUT /api/authorizations/{request_id} — corrección de autorizaciones y días anteriores.`

* Cambio sobre la Etapa 1: un pedido ya autorizado puede volver a editarse mientras sea de la fecha actual o de una fecha futura y ninguna de sus comidas haya sido entregada.  

* Reglas de negocio: cada corrección conserva las cantidades pedidas, recalcula las autorizadas y registra el usuario, la fecha, la hora y el estado anterior de cada solicitud modificada. Los pedidos de días anteriores no pueden autorizarse ni corregirse, y un pedido rechazado no puede autorizarse.  

* Errores: el 409 de la Etapa 1 deja de aplicarse a los pedidos ya autorizados. Ahora corresponde 409 si el pedido es de un día anterior, si alguna de sus comidas ya fue entregada o si el pedido fue rechazado.
  
  #### `POST /api/authorizations/{request_id}/reject — motivo obligatorio y días anteriores.`

* Cambio sobre la Etapa 1: el motivo de rechazo pasa a ser obligatorio y se devuelve en el detalle del pedido, también en GET /api/requests/{request\_id} para el Jefe de Servicio.  

* Reglas de negocio: no pueden rechazarse pedidos de días anteriores ni pedidos ya rechazados. Para dejar sin efecto un pedido ya autorizado se corrige su autorización marcando las solicitudes como no autorizadas.  

* Errores adicionales: 400 si falta el motivo; 409 si el pedido es de un día anterior o ya estaba rechazado.
  
  #### `PUT /api/authorizations/{request_id} — cambios simultáneos sobre un pedido.`

* Cambio sobre la Etapa 1: el detalle de un pedido incluye la fecha y hora de su última modificación, y PUT /api/authorizations/{request\_id} debe recibirla junto con las solicitudes autorizadas.  

* Reglas de negocio: si el pedido se modificó después de que el Servicio de Alimentación lo abrió, por ejemplo porque el Jefe de Servicio agregó o quitó personas, la autorización no se registra para que se revise la versión actual.  

* Errores adicionales: 409 si la fecha y hora de última modificación enviada no coincide con la actual del pedido.
  
  #### `GET /api/authorization-dates — fechas con pedidos registrados.`

* Rol(es): Servicio de Alimentación.  

* Entrada: rango de fechas y, opcionalmente, sector y estado.  

* Salida: listado de las fechas del rango que tienen pedidos, con la cantidad de pedidos pendientes, autorizados y rechazados de cada una.  

* Reglas de negocio: se usa para marcar en el calendario los días con datos y navegar solo entre ellos en las vistas diarias y semanales.  

* Errores: 400 si falta el rango de fechas o es inválido; 403 si lo invoca un usuario sin rol Servicio de Alimentación.
  
  #### `POST /api/resident-lunches — generar los almuerzos de los residentes.`

* Rol(es): Servicio de Alimentación.  

* Entrada: fecha o rango de fechas y, opcionalmente, la lista de personas (person\_id) a excluir.  

* Salida: cantidad de almuerzos generados y listado de los omitidos, con el motivo de cada uno.  

* Reglas de negocio: genera una solicitud de almuerzo ya autorizada por cada persona activa de tipo Residente y cada fecha del rango; no consume cupos de ningún sector; omite a quienes ya tengan el almuerzo de esa fecha asignado en un pedido de un sector; registra la fecha, la hora y el usuario que realizó la operación. Los almuerzos se registran, ya autorizados, en el pedido de cada fecha del sector Residentes; si ese pedido ya existe, solo se agregan los residentes que falten. El sector Residentes lo crea el Administrador como cualquier otro sector, no tiene Jefes de Servicio ni cupos asociados, y permite que estos almuerzos aparezcan como un sector más en GET /api/authorized-meals, en los totales y en los reportes.  

* Errores: 400 si el rango de fechas es inválido o incluye fechas pasadas; 400 si no existe el sector Residentes; 403 si lo invoca un usuario sin rol Servicio de Alimentación.

### **Cupos por sector**

#### `PUT /api/quotas/{quota_id} — validación de la nueva cantidad.`

* Cambio sobre la Etapa 1: se elimina el error 400 cuando la nueva cantidad es menor a lo ya entregado en el período, porque la modificación de un cupo solo se aplica a los pedidos que se registren después del cambio y no afecta pedidos ni entregas existentes.  
* Errores: 400 si la cantidad no es mayor que cero o el sector está inactivo; 404 si el cupo no existe; 409 si ya existe otro cupo para el mismo sector y tipo de comida.

### **Entregas**

#### `POST /api/deliveries — tipo de menú y responsable del retiro.`

* Cambio sobre la Etapa 1: la entrada ya no incluye el tipo de menú entregado. El servidor lo toma de la solicitud autorizada de cada persona; si el cliente lo envía, se ignora.  
* Entrada: personas incluidas en el retiro (person\_id de cada una), tipo de comida y responsable del retiro: el person\_id de una de las personas incluidas o, si se trata de un tercero que no está registrado como personal, su DNI y su nombre y apellido.  
* Reglas de negocio: el responsable es obligatorio cuando el retiro incluye más de una persona; si incluye una sola, esa persona es el responsable por defecto.  
* Errores adicionales: 400 si falta el responsable en un retiro de varias personas o si el DNI del tercero no tiene un formato válido.

### **Resúmenes**

#### `GET /api/summaries/requests, GET /api/summaries/authorizations y GET /api/summaries/deliveries — condición Regular o Excepción.`

* Cambio sobre la Etapa 1: agregar el filtro opcional condición (regular, excepción o todas) y el agrupamiento por condición, y devolver en la salida los totales de solicitudes regulares y por excepción por separado, además del total general.  
* Reglas de negocio: los almuerzos de residentes generados por el Servicio de Alimentación pertenecen al sector Residentes y no tienen condición Regular o Excepción, por lo que se informan por separado de esos dos totales.  
* Errores adicionales: 400 si el valor del filtro de condición o del agrupamiento es inválido.

### **Exportaciones**

#### `GET /api/authorized-meals y GET /api/summaries/* — exportación a CSV.`

* Cambio sobre la Etapa 1: estos endpoints aceptan el parámetro opcional formato=csv. Con ese parámetro devuelven el resultado completo para los filtros recibidos, sin paginación, como archivo CSV.  
* Rol(es): Servicio de Alimentación.  
* Reglas de negocio: se aplican los mismos filtros, permisos y validaciones que en la consulta paginada, y el rango de fechas es obligatorio. En GET /api/authorized-meals, el CSV tiene una fila por persona con las columnas apellido y nombre, DNI, sector, desayuno, almuerzo, merienda, cena y tipo de menú. En los resúmenes, el CSV contiene los mismos totales y agrupamientos que la respuesta en JSON.  
* Errores adicionales: 400 si falta el rango de fechas o el valor de formato es inválido; 403 si lo invoca un usuario sin rol Servicio de Alimentación.

# **Requisitos técnicos y pautas de trabajo**

## 1 Requisitos técnicos

* El prototipo debe desarrollarse utilizando **Python**, **JavaScript**, **HTML5**, **CSS3** y **PostgreSQL**, respetando el modelo en capas **MVC**.  

* Seguir las guías de estilo de Python y documentar todo el código Python con **docstrings**.  

* Uso obligatorio de **Jinja** como motor de plantillas para la aplicación privada.  

* La aplicación privada debe desarrollarse con el framework **Flask**.  

* Validar todos los datos de entrada tanto en el cliente como en el servidor.  
  
  * Las validaciones del lado del servidor deben implementarse en un módulo aparte que reciba los datos y devuelva el resultado.  
  * Ejemplos de validaciones: solo números en un DNI, solo caracteres válidos para un nombre, opciones de lista que pertenezcan al conjunto permitido, etc.  

* **Contraseñas**: deben almacenarse utilizando hash seguro (bcrypt, Argon2 o equivalente).  
  **Seguridad contra inyección SQL**: toda interacción con la base de datos debe realizarse a través de **SQLAlchemy** para evitar inyecciones SQL.  

* Se permite el uso de librerías que facilitan tareas (conexiones a servicios externos, parseo, patrones de buenas prácticas, validaciones de datos, etc.), siempre que todos los miembros del equipo puedan explicar su funcionamiento y propósito. Consultar con el ayudante si el uso de la misma está permitido.  

* **Login:** no se permite el uso de librerías que abstraiga completamente el proceso (por ejemplo, Flask-Login), para asegurar comprensión de la implementación.  

* Para la interacción con la base de datos, utilizar **SQLAlchemy** como ORM para mantener una capa de abstracción.  

* Aplicar buenas prácticas de **semántica web en HTML5**, usando correctamente las etiquetas del lenguaje.  

* Versionar todas las entregas con **git**, siguiendo **Versionado Semántico** (por ejemplo, etapa 1 → v1.x.x).  

* Se permite el uso de frameworks CSS como **Bootstrap**, **Foundation**, **Bulma** o **Tailwind CSS**.  

* **Manejo de logs**: implementar registro básico de eventos y errores en backend para facilitar depuración.  

* **Control de dependencias**: mantener actualizados y controlados pyproject.toml (Poetry) y package.json con versiones definidas para evitar incompatibilidades.  

* Todas las vistas deben ser **responsive** contemplando al menos tres resoluciones cómo mínimo (si quiere utilizar las sugeridas por el framework que utilice comuníquelo al ayudante):  
  
  * \< 767px (móviles)  
  * 768px – 1024px (tablets)  
  * \> 1025px (portátiles y escritorio)  

* Se debe utilizar VueJs (versión 3.5.X) como framework de desarrollo web para la aplicación pública/portal.
  
  ## 2 Pautas de trabajo y entrega

* La entrega es obligatoria. Todos los integrantes deben participar en la defensa.  

* El ayudante evaluará el progreso y participación mediante consultas online y seguimiento en **GitLab**.  

* El proyecto se deberá realizar en grupos de **cinco integrantes**.  

* Deben ser visibles los aportes de cada integrante tanto en **GitLab** como en la defensa.  

* La defensa será virtual, salvo que se acuerde presencial por falta de medios técnicos (**micrófono y cámara**).  

* El trabajo será evaluado desde el **servidor de la cátedra**. No se aceptarán entregas fuera del tiempo y forma establecidos.  

* Funcionalidades no terminadas en la etapa 1 podrán completarse en la etapa siguiente.
  
  ## 3 Información del servidor

* **Lenguaje:** Python 3.14.4  

* **Servidor web:** nginx/1.28.3 (Ubuntu)  

* **Dependencias Python:** Poetry 2.4.1  

* **Base de datos:** PostgreSQL 16

[image1]: <data:image/png;base64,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>





**

#### Aclaraciones del 2/11

* En el modo quiosco, las entregas (desayuno, almuerzo, etc) las define el comedor o puede seleccionar la persona a cualquier horario. Respuesta: vas a tener el horario actual en pantalla y vas a tener un botón para pasar al siguiente turno. Pero no al anterior. ¿Pueden quedar baches horarios? 

* Error 500 con re intento permitido? **Respuesta: ** Cada vez que entras al pedido, chequeas el estado. Si esta en modificación sale recarga, sino autorización  

* El tipo de menú es una constante para la persona?** respuesta:** El tipo de menú esta asociado a la persona, no al pedido ni solicitud.

* El almuerzo de los residentes lo genera el Servicio de Alimentación para todos ellos (ver Módulo de Autorización). Por eso, el Jefe de Servicio normalmente solicita para los residentes las demás comidas, como la cena. Si carga el almuerzo de un residente que ya lo tiene generado, la API lo rechaza (409).?

* ¿Qué pasa si un jefe de sector quiere marcar el almuerzo de un residente que ya tiene marcado por servicio de alimentación? cual prevalece?**respuesta:**  el jefe no puede marcarle el almuerzo al residente. Solo el sector de alimentación. Cargar el almuerzo de residentes a todos los residentes. 

* Se puede retirar en cualquier horario una comida?. **Respuesta:**  no lo deja, porque no se registra entrega.

* Residentes: el Jefe de sector puede consultar a todos los residentes del hospital. Nombre, DNI. Un residente puede pasar a fijo de un sector. (en revisión)

* Se debe registrar quien retira y de quien retira

* Reporte: pedidos, autorizaciones y entregas.

* Es por solicitud los filtros y flujo del sistema, no por pedido.

**
