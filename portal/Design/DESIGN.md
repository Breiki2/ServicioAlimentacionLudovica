# Portal Ludovica — Referencia de estilo
> Invernadero al anochecer: un escenario verde pino profundo donde una sola palabra en menta ilumina cada titular.

**Tema:** mixto (bandas oscuras de escenario + contenido claro), con modo oscuro completo.

Este documento adapta el sistema de referencia original (duotono oscuro/claro, una palabra destacada en itálica por titular, componentes planos y muy redondeados) a la identidad verde de la aplicación privada de administración (`admin/static/styles.css`). Las medidas están normalizadas; los roles y recomendaciones son interpretados. Los ejemplos HTML son reconstrucciones, no componentes del código.

El portal público (Vue, Etapa 2) usa el mismo ADN cromático que la administración, pero con más volumen: el admin reserva el verde al 10 % de la interfaz (estados activos y acciones); el portal lo lleva al escenario completo. El fondo **Pino** (`#0A2E2C`) es exactamente la sombra del duotono del login del admin, y el acento **Menta** (`#5CC2BA`) es el primario del tema oscuro del admin. Así, quien pasa de una app a la otra reconoce la misma marca, solo que el portal está “encendido”.

El sistema corre sobre un duotono pino-y-hueso: un verde pino profundo para hero, encabezado y pie; un blanco cálido apenas verdoso para el contenido; y un único verde menta luminoso que se apropia de palabras sueltas dentro de los titulares —en itálica— para dar carácter teatral. La menta está racionada: aparece como palabra destacada, botón principal relleno y pequeños puntos decorativos, nunca como superficie. Las superficies son planas; la profundidad surge del contraste entre bandas oscuras y claras, no de sombras ni degradados. Los componentes son generosos y redondeados: 26px para botones, 200px para píldoras y chips, 10px para tarjetas. La tipografía es una sola familia, Plus Jakarta Sans: los titulares en peso 800 con tracking negativo e interlineado ajustado, y el cuerpo en 400 con interlineado amplio.

## Continuidad con la administración

| Token del admin (`styles.css`) | Valor | Equivalente en el portal | Uso compartido |
|------|-------|-------|------|
| `--login-sombra` | `#0A2E2C` | `--color-pino` | Fondo del login del admin = escenario del portal |
| `--color-primary-dark` | `#10504E` | `--color-bosque` | Titulares sobre fondo claro, hover de acciones |
| `--color-primary` | `#176B68` | `--color-ludovica` | Enlaces, acciones secundarias y palabra destacada sobre fondo claro |
| `--color-primary` (oscuro) | `#5CC2BA` | `--color-menta` | Acento luminoso del portal (botón principal, palabra destacada sobre Pino) |
| `--login-luz` | `#86B5AE` | `--color-salvia` | Luz del duotono fotográfico, íconos sobre Pino |
| `--color-primary-light` | `#E8F4F3` | `--color-niebla-menta` | Tarjetas destacadas / seleccionadas |
| `--color-text` | `#1F2A30` | `--color-tinta` | Texto principal sobre claro |
| `--color-text-secondary` | `#4E5D64` | `--color-musgo-gris` | Texto secundario |
| `--color-border` | `#D5DCDF` | `--color-plata` | Bordes finos |
| `--color-border-strong` | `#7A8A92` | `--color-piedra` | Bordes de controles (3.5:1, WCAG 1.4.11) |
| `--color-success/warning/error/info` | — | mismos valores | Mensajes y estados: idénticos en ambas apps |

Regla: **nunca** definir en el portal un verde que no esté en esta tabla o en la de tokens. Si el admin cambia su primario, el portal se ajusta con él.

## Tokens — Colores

| Nombre | Valor | Token | Rol |
|------|-------|-------|------|
| Pino | `#0A2E2C` | `--color-pino` | Lienzo del hero, encabezado y pie; fondo de la marca. Verde casi negro, la firma oscura de la marca (sombra del login del admin) |
| Bosque | `#10504E` | `--color-bosque` | Titulares y texto de UI sobre superficies claras; superficie oscura secundaria cuando Pino resulta pesado. El verde de trabajo |
| Menta | `#5CC2BA` | `--color-menta` | Botones rellenos principales, palabra destacada en titulares sobre Pino, estado de navegación seleccionado y puntos decorativos. El único tono luminoso: una palabra o un control por pantalla |
| Verde Ludovica | `#176B68` | `--color-ludovica` | Primario del admin. En el portal: enlaces, botón principal sobre fondo claro y palabra destacada en secciones claras (Menta no alcanza contraste sobre Hueso) |
| Salvia | `#86B5AE` | `--color-salvia` | Íconos y texto auxiliar sobre Pino; luz del duotono fotográfico |
| Pizarra verde | `#3A5254` | `--color-pizarra` | Texto de cuerpo y enlaces corridos sobre Hueso donde Bosque resulta pesado. Lleva el tinte de marca al texto |
| Musgo gris | `#4E5D64` | `--color-musgo-gris` | Texto secundario, descripciones, ayudas y trazos de íconos apagados sobre claro |
| Piedra | `#7A8A92` | `--color-piedra` | Bordes de controles y botones contorneados; texto deshabilitado o placeholder |
| Tinta | `#1F2A30` | `--color-tinta` | Texto principal y bordes de alto contraste sobre claro. Reemplaza al negro puro |
| Hueso | `#FAFCFB` | `--color-hueso` | Fondo de todas las secciones de contenido y tarjetas; texto sobre Pino |
| Plata | `#D5DCDF` | `--color-plata` | Bordes finos de tarjetas y separadores de listas. La grilla neutra (los contornos de inputs van en Piedra) |
| Neblina | `#B9C6C8` | `--color-neblina` | Bordes y divisores sutiles donde Plata resulta oscuro; placeholder secundario |
| Rocío | `#EAF5EE` | `--color-rocio` | Lavado verde cálido para fondos de íconos, tarjetas decorativas y hover de navegación. La superficie más cálida |
| Brote | `#F1F8F6` | `--color-brote` | Tarjetas elevadas y modales sobre Hueso. Un susurro verde sin competir con Menta |
| Niebla menta | `#E8F4F3` | `--color-niebla-menta` | Fondo de tarjetas destacadas o seleccionadas (primary-light del admin) |
| Menta pálida | `#D3EEEA` | `--color-menta-palida` | Botones secundarios, fondos de etiquetas; el relleno de marca más suave |
| Ámbar | `#FFD98A` | `--color-ambar` | Contrapunto cálido puntual: indicadores de “hoy”, avisos destacados y estrellas. Nunca en titulares ni como segundo acento de marca |

### Contrastes verificados (WCAG 2.1)

| Combinación | Ratio | Uso permitido |
|------|------|------|
| Menta `#5CC2BA` sobre Pino `#0A2E2C` | 6.9:1 | Texto, palabra destacada, botón |
| Pino sobre Menta (texto de botón) | 6.9:1 | Texto del botón principal |
| Hueso sobre Pino | ~14:1 | Texto de hero y pie |
| Salvia `#86B5AE` sobre Pino | ~6.4:1 | Texto auxiliar en hero |
| Verde Ludovica `#176B68` sobre Hueso | ~6.1:1 | Enlaces, palabra destacada en secciones claras |
| Tinta sobre Hueso | ~14:1 | Cuerpo principal |
| Menta sobre Hueso | ~2.1:1 | **Prohibido para texto.** Solo puntos o rellenos con texto Pino |

## Tokens — Tipografía

### Plus Jakarta Sans — familia única · `--font-sans`
Todo el portal usa **una sola familia**: titulares, cuerpo, etiquetas, tablas y botones. Es sobria y legible en tamaños chicos, con carácter propio en los pesos altos y una itálica real para la palabra destacada. La jerarquía se construye con peso, tamaño y tracking, no mezclando fuentes.
- **Respaldo:** system-ui (la misma pila del admin)
- **Pesos:** 400 (cuerpo), 500 (navegación, datos), 600 (etiquetas, botones secundarios), 700 (subtítulos, botones), 800 (titulares y cifras)
- **Itálica:** 500–600, solo para la palabra destacada de cada titular (Menta sobre Pino, Verde Ludovica sobre Hueso)
- **Tracking:** −0.035em en display, −0.02em en títulos, 0.08em en mayúsculas pequeñas (eyebrows)
- **Interlineado:** 1.05–1.2 en titulares, 1.5–1.6 en cuerpo

### Escala tipográfica

| Rol | Familia | Peso | Tamaño | Interlineado | Token |
|------|--------|--------|------|-------------|-------|
| caption | Plus Jakarta Sans | 500 | 12px | 1.5 | `--text-caption` |
| body-sm | Plus Jakarta Sans | 400 | 14px | 1.55 | `--text-body-sm` |
| body | Plus Jakarta Sans | 400 | 16px | 1.5 | `--text-body` |
| subheading | Plus Jakarta Sans | 400 | 18px | 1.4 | `--text-subheading` |
| heading-sm | Plus Jakarta Sans | 700 | 22px | 1.35 | `--text-heading-sm` |
| heading | Plus Jakarta Sans | 700 | 32px | 1.25 | `--text-heading` |
| heading-lg | Plus Jakarta Sans | 700 | 43px | 1.2 | `--text-heading-lg` |
| display | Plus Jakarta Sans | 700 | 60px | 1.15 | `--text-display` |
| display-xl | Plus Jakarta Sans | 800 | 69px | 1.1 | `--text-display-xl` |

En móvil (< 767px) los tamaños display bajan un escalón: display-xl → 43px, display → 36px, heading-lg → 32px. Usar `clamp()` para la transición.

## Tokens — Espaciado y formas

**Densidad:** cómoda (más aire que el admin, que es denso y operativo).

### Escala de espaciado

| Nombre | Valor | Token |
|------|-------|-------|
| 5 | 5px | `--spacing-5` |
| 8 | 8px | `--spacing-8` |
| 10 | 10px | `--spacing-10` |
| 12 | 12px | `--spacing-12` |
| 14 | 14px | `--spacing-14` |
| 15 | 15px | `--spacing-15` |
| 18 | 18px | `--spacing-18` |
| 20 | 20px | `--spacing-20` |
| 25 | 25px | `--spacing-25` |
| 30 | 30px | `--spacing-30` |
| 40 | 40px | `--spacing-40` |
| 75 | 75px | `--spacing-75` |
| 90 | 90px | `--spacing-90` |
| 113 | 113px | `--spacing-113` |
| 170 | 170px | `--spacing-170` |

### Radios

| Elemento | Valor |
|---------|-------|
| etiquetas | 200px |
| tarjetas | 10px |
| píldoras | 200px |
| inputs | 10px |
| botones | 26px |

El admin usa 6/8/12px por ser una herramienta densa; el portal es más redondeado a propósito. La tarjeta de 10px es el punto de encuentro entre ambos.

### Layout

- **Ancho máximo de página:** 1200px
- **Separación entre secciones:** 75px (40px en móvil)
- **Padding de tarjeta:** 30px (20px en móvil)
- **Separación entre elementos:** 10px
- **Objetivo táctil mínimo:** 44px (`--touch-target: 2.75rem`, igual que el admin; crítico en el kiosco del Comedor)
- **Puntos de corte:** < 767px, 768–1024px, > 1025px (los mismos del enunciado y del admin)

## Componentes

### Botón principal relleno (Menta)
**Rol:** Llamado a la acción principal del hero y de cada sección oscura.

Fondo Menta (`#5CC2BA`), texto Pino (`#0A2E2C`), radio 26px, padding 14px 28px, Plus Jakarta Sans 500 a 15–16px, sin borde. Hover: fondo `#8FDCD5` (primary-dark del admin en oscuro). Foco: anillo de 3px Hueso con offset 2px. Un solo CTA de este tipo por zona.

### Botón principal sobre fondo claro (Verde Ludovica)
**Rol:** CTA en secciones Hueso, formularios y pantallas operativas.

Fondo `#176B68`, texto Hueso, radio 26px, mismo padding. Hover `#10504E`. Es el mismo botón primario del admin con el radio del portal: garantiza que “la acción principal” se vea igual en ambas apps.

### Botón fantasma (contorno sobre oscuro)
**Rol:** Acción secundaria sobre las bandas Pino.

Fondo transparente, borde 1px Hueso, texto Hueso, radio 26px, padding 14px 28px, Plus Jakarta Sans 500. Junto al botón Menta en el hero. Variante con ícono: círculo pequeño con flecha.

### Píldora de acceso (navegación)
**Rol:** CTA persistente arriba a la derecha (“Ingresar”).

Fondo Rocío (`#EAF5EE`), texto Pino, radio 200px, padding 8px 18px, Plus Jakarta Sans 500 a 14px. La forma píldora distingue el acceso siempre disponible de los CTA contextuales.

### Enlace de navegación (encabezado)
**Rol:** Ítems de navegación principal.

Texto Hueso sobre encabezado Pino, Plus Jakarta Sans 500 a 15px, sin subrayado, opacidad 85 %. Activo/hover: opacidad 100 % con subrayado Menta de 2px (equivale al indicador de sección activa del menú lateral del admin). Usar `aria-current="page"` en el activo.

### Tarjeta de contenido (Hueso)
**Rol:** Tarjetas de grillas de funcionalidades, accesos por rol y resúmenes.

Fondo Hueso, borde 1px Plata, radio 10px, padding 30px, sin sombra. Contiene un ícono en círculo Rocío de 40px, título Plus Jakarta Sans 700 a 22px en Bosque y texto Musgo gris.

### Tarjeta destacada (Niebla menta)
**Rol:** Tarjeta elevada o seleccionada.

Fondo Niebla menta (`#E8F4F3`), borde 1px Neblina, radio 10px, padding 30px. Sobresale de una grilla de tarjetas Hueso sin usar sombra. Es el mismo fondo que el admin usa para filas/ítems activos.

### Píldora de filtro / pestaña
**Rol:** Filtros, selectores de pestaña, etiquetas de categoría (tipo de comida, menú, estado).

Fondo Menta pálida (`#D3EEEA`) o Rocío, texto Pino o Bosque, radio 200px, padding 6px 14px, Plus Jakarta Sans 500 a 13px. Activa: fondo Verde Ludovica con texto Hueso (sobre fondo claro) o Menta con texto Pino (sobre Pino).

### Insignias de estado (Regular / Excepción, Confirmado / Autorizado / Rechazado / Entregado)
**Rol:** Estados del circuito de comidas.

Píldora 200px, padding 4px 12px, Plus Jakarta Sans 500 a 12px, con punto de 6px a la izquierda. Usan los colores semánticos del admin (`--color-success`, `--color-warning`, `--color-error`, `--color-info`) con fondo al 12 % (`color-mix`) y texto en el color pleno. El estado nunca se comunica solo por color: siempre lleva texto.

### Tarjeta de tabla de datos
**Rol:** Listados de pedidos, autorizaciones y entregas.

Fondo Hueso, radio 10px, separadores de fila 1px Plata, padding de fila 16px. Encabezados Plus Jakarta Sans 700 a 12px en mayúsculas, Musgo gris. Filas seleccionadas: fondo Brote. Columnas numéricas (pedidas / autorizadas / entregadas) alineadas a la derecha en Plus Jakarta Sans 500 con `font-variant-numeric: tabular-nums`. En móvil la tabla pasa a lista de tarjetas.

### Cifra destacada (resumen)
**Rol:** Totales de pedidas, autorizadas y entregadas.

Número Plus Jakarta Sans 800 a 43px en Bosque (o Hueso sobre Pino), etiqueta Plus Jakarta Sans 500 a 13px en Musgo gris debajo. La diferencia se muestra como píldora pequeña. Una sola cifra por fila puede llevar el punto Menta.

### Kiosco de entrega (Sector Comedor)
**Rol:** Búsqueda por DNI en tablet.

Banda Pino a pantalla completa, campo de DNI Plus Jakarta Sans 500 a 32px sobre Hueso con radio 10px y alto mínimo 64px, botón principal Menta de alto 56px. Resultado en tarjeta Hueso con nombre en Plus Jakarta Sans 700 a 32px y menú en píldora. Es la pantalla más “vistosa” del sistema: grande, legible a un metro de distancia.

### Logotipo
**Rol:** Marca en encabezado y pie.

“Ludovica” en Plus Jakarta Sans 800 en minúscula, seguido de un descriptor (“comedor”, “alimentación”) en Plus Jakarta Sans 400 a la misma altura x. El punto de la “i” puede ser un círculo Menta: es el único glifo propio. Color adaptable: Hueso + Menta sobre Pino; Bosque + Verde Ludovica sobre Hueso.

### Titular hero (display)
**Rol:** Copy principal sobre Pino.

Plus Jakarta Sans 700 a 60–69px, texto Hueso, interlineado 1.1–1.15, centrado. Contiene una palabra en Plus Jakarta Sans itálica 400–500 al mismo tamaño en Menta. Bajada en Plus Jakarta Sans 400 a 18px Salvia, ancho máximo 640px.

```html
<h1 class="hero__titulo">Cada comida, <em class="destacado">a tiempo</em> y en su lugar</h1>
```

## Hacer y no hacer

### Hacer
- Renderizar cada titular de hero o sección con exactamente una palabra destacada en itálica: Menta sobre Pino, Verde Ludovica sobre Hueso.
- Usar 26px de radio para botones y controles; reservar 200px para píldoras, etiquetas y el acceso.
- Mantener display (43px+) con interlineado ≤ 1.2.
- Construir profundidad con el contraste de bandas Pino/Hueso, no con sombras. Las tarjetas llevan borde 1px Plata.
- Usar una sola familia (Plus Jakarta Sans) en todo el portal; no mezclar tipografías.
- Mantener Hueso para contenido y Pino para hero/encabezado/pie: los dos únicos lienzos.
- Racionar Menta a un elemento por pantalla: un CTA, una palabra, un estado seleccionado o un punto.
- Reutilizar los colores semánticos del admin para mensajes y estados, sin variantes propias.
- Usar las fotos del hospital (`admin/static/hospital*.jpg`) en duotono Pino→Salvia, igual que el login del admin.

### No hacer
- No usar sombras en tarjetas ni botones; la única excepción son los menús desplegables.
- No poner la palabra destacada en estilo recto: debe ir en itálica para conservar su significado.
- No usar Menta como fondo de sección, degradado o superficie grande; tampoco como texto sobre fondo claro (2.1:1).
- No introducir un segundo acento (violeta, rosa, azul de marca). El sistema es monocromático verde con una luz menta; Ámbar es solo un indicador puntual.
- No usar blanco puro (`#FFFFFF`) como fondo de página: el lienzo es Hueso. (Los inputs pueden ser blancos, como en el admin.)
- No usar radios menores a 10px ni mayores a 200px. Tres valores: 10, 26, 200.
- No superar 1.25 de interlineado en display.
- No inventar verdes nuevos: todo verde sale de la tabla de continuidad con el admin.

## Superficies

| Nivel | Nombre | Valor | Propósito |
|-------|------|-------|---------|
| 0 | Hueso | `#FAFCFB` | Lienzo base de las secciones de contenido |
| 1 | Brote | `#F1F8F6` | Tarjetas elevadas y modales |
| 2 | Rocío | `#EAF5EE` | Tarjetas decorativas y fondos de íconos |
| 3 | Niebla menta | `#E8F4F3` | Contenido destacado/seleccionado |
| 4 | Bosque | `#10504E` | Superficie oscura sobre contenido claro |
| 5 | Pino | `#0A2E2C` | Escenario de hero, encabezado y pie |

## Modo oscuro

El admin ya ofrece tema oscuro (`data-theme="dark"` o preferencia del sistema); el portal debe respetar la misma preferencia y la misma clave de almacenamiento para que el usuario no tenga que elegir dos veces.

| Token | Claro | Oscuro |
|------|------|------|
| `--color-hueso` (lienzo) | `#FAFCFB` | `#0F1719` |
| `--color-brote` | `#F1F8F6` | `#172124` |
| `--color-rocio` | `#EAF5EE` | `#1C282B` |
| `--color-niebla-menta` | `#E8F4F3` | `#173B39` |
| `--color-pino` (escenario) | `#0A2E2C` | `#051716` |
| `--color-tinta` | `#1F2A30` | `#E6EDEF` |
| `--color-musgo-gris` | `#4E5D64` | `#A3B3B9` |
| `--color-plata` | `#D5DCDF` | `#2A383C` |
| `--color-ludovica` (destacado sobre lienzo) | `#176B68` | `#5CC2BA` |

En oscuro, la palabra destacada y los enlaces pasan a Menta en todo el sitio, y el contraste de bandas se logra con Pino `#051716` contra el lienzo `#0F1719` más un borde superior 1px Plata.

## Elevación

La profundidad proviene del contraste entre bandas Pino y Hueso, no de sombras. Tarjetas, modales y superficies elevadas usan bordes 1px Plata y tintes (Brote, Rocío). El único efecto de sombra está en menús desplegables y paneles de navegación: `0 8px 24px rgb(10 46 44 / 12%)`, teñida con Pino.

## Imágenes

A diferencia del admin, el portal sí usa fotografía como elemento protagonista: la fachada y espacios del hospital (`admin/static/hospital*.jpg`) en el hero, tratadas en duotono (escala de grises → capa `mix-blend-mode: color` en Salvia → velo Pino al 60–75 %) exactamente como `.login-fondo` del admin. Esto da continuidad inmediata: la pantalla de ingreso del admin y el hero del portal son la misma escena. Sobre ella flotan tarjetas de producto (resumen del día, pedido nominado) con marco de ventana y tres puntos Menta/Bosque/Neblina. Sin fotos de stock ni ilustraciones abstractas. Íconos planos, de un solo trazo, monocromos en Musgo gris o Salvia.

## Layout

Banda hero Pino a ancho completo (foto en duotono, titular centrado, bajada, fila de dos botones y tarjetas de producto superpuestas que cruzan hacia la sección siguiente), seguida de secciones Hueso. Ritmo repetido: bloque de titular centrado (ancho máximo 720px) y filas alternadas de dos columnas texto/visual. Accesos por rol (Jefe de Servicio, Servicio de Alimentación, Sector Comedor) en grilla de 3 tarjetas, que pasa a 1 columna en móvil. El pie vuelve a Pino con columnas de enlaces y una banda de marca “Hospital de Niños Sor María Ludovica”. Contenedor centrado de 1200px. Navegación en barra superior fija: logo a la izquierda, navegación al centro, píldora de acceso a la derecha; en móvil, menú desplegable con objetivos de 44px.

## Guía para agentes

**Referencia rápida de color**
- texto principal sobre claro: `#1F2A30`
- texto sobre Pino: `#FAFCFB`
- texto secundario sobre claro: `#4E5D64`
- titulares sobre claro: `#10504E`
- fondo claro: `#FAFCFB`
- escenario oscuro: `#0A2E2C`
- borde fino: `#D5DCDF`
- acento / destacado sobre oscuro: `#5CC2BA` (Menta)
- acento / destacado sobre claro: `#176B68` (Verde Ludovica)
- acción principal: Menta con texto Pino sobre oscuro; Verde Ludovica con texto Hueso sobre claro

**Ejemplos de prompts de componentes**

1. *Botón principal en hero:* fondo `#5CC2BA`, texto `#0A2E2C`, radio 26px, padding 14px 28px, Plus Jakarta Sans 500 a 16px, hover `#8FDCD5`, foco con anillo de 3px `#FAFCFB`.

2. *Grilla de accesos por rol:* tres tarjetas sobre `#FAFCFB`, padding 30px, radio 10px, borde 1px `#D5DCDF`. Cada una con un círculo Rocío (`#EAF5EE`) de 40px con ícono monocromo, título Plus Jakarta Sans 700 a 22px en `#10504E` y texto Plus Jakarta Sans 400 a 16px en `#4E5D64`, separados 15px.

3. *Titular de sección clara:* Plus Jakarta Sans 700 a 43px en `#10504E`, interlineado 1.2, con una palabra en `<em>` itálica, peso 500, color `#176B68`.

## Inicio rápido

### Propiedades CSS

```css
:root {
  /* Colores */
  --color-pino: #0A2E2C;
  --color-bosque: #10504E;
  --color-menta: #5CC2BA;
  --color-menta-hover: #8FDCD5;
  --color-ludovica: #176B68;
  --color-salvia: #86B5AE;
  --color-pizarra: #3A5254;
  --color-musgo-gris: #4E5D64;
  --color-piedra: #7A8A92;
  --color-tinta: #1F2A30;
  --color-hueso: #FAFCFB;
  --color-plata: #D5DCDF;
  --color-neblina: #B9C6C8;
  --color-rocio: #EAF5EE;
  --color-brote: #F1F8F6;
  --color-niebla-menta: #E8F4F3;
  --color-menta-palida: #D3EEEA;
  --color-ambar: #FFD98A;

  /* Semánticos: idénticos al admin */
  --color-success: #1E6E40;
  --color-warning: #ED9B24;
  --color-error: #B42318;
  --color-info: #1A5FB4;

  /* Tipografía */
  --font-sans: 'Plus Jakarta Sans', system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;

  --text-caption: 12px;      --leading-caption: 1.5;
  --text-body-sm: 14px;      --leading-body-sm: 1.55;
  --text-body: 16px;         --leading-body: 1.5;
  --text-subheading: 18px;   --leading-subheading: 1.4;
  --text-heading-sm: 22px;   --leading-heading-sm: 1.35;
  --text-heading: 32px;      --leading-heading: 1.25;
  --text-heading-lg: clamp(32px, 4vw, 43px);  --leading-heading-lg: 1.2;
  --text-display: clamp(36px, 5.5vw, 60px);   --leading-display: 1.15;
  --text-display-xl: clamp(43px, 6.5vw, 69px); --leading-display-xl: 1.1;

  --font-weight-regular: 400;
  --font-weight-medium: 500;
  --font-weight-bold: 700;
  --font-weight-extrabold: 800;

  /* Espaciado */
  --spacing-5: 5px;   --spacing-8: 8px;    --spacing-10: 10px;  --spacing-12: 12px;
  --spacing-14: 14px; --spacing-15: 15px;  --spacing-18: 18px;  --spacing-20: 20px;
  --spacing-25: 25px; --spacing-30: 30px;  --spacing-40: 40px;  --spacing-75: 75px;
  --spacing-90: 90px; --spacing-113: 113px; --spacing-170: 170px;

  /* Layout */
  --page-max-width: 1200px;
  --section-gap: 75px;
  --card-padding: 30px;
  --element-gap: 10px;
  --touch-target: 2.75rem;

  /* Radios */
  --radius-cards: 10px;
  --radius-inputs: 10px;
  --radius-buttons: 26px;
  --radius-pills: 200px;

  /* Elevación (solo desplegables) */
  --shadow-menu: 0 8px 24px rgb(10 46 44 / 12%);

  /* Duotono fotográfico (mismo que el login del admin) */
  --foto-sombra: var(--color-pino);
  --foto-luz: var(--color-salvia);

  color-scheme: light;
}

@media (max-width: 767px) {
  :root { --section-gap: 40px; --card-padding: 20px; }
}

:root[data-theme="dark"] {
  --color-hueso: #0F1719;
  --color-brote: #172124;
  --color-rocio: #1C282B;
  --color-niebla-menta: #173B39;
  --color-pino: #051716;
  --color-tinta: #E6EDEF;
  --color-musgo-gris: #A3B3B9;
  --color-plata: #2A383C;
  --color-ludovica: #5CC2BA;
  --color-bosque: #8FDCD5;
  --color-salvia: #4A7F79;
  --color-success: #6FD39A;
  --color-warning: #F0B054;
  --color-error: #F2867A;
  --color-info: #7FB4F0;
  color-scheme: dark;
}
/* Repetir el bloque anterior dentro de
   @media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { ... } }
   igual que hace admin/static/styles.css. */
```
