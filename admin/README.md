# Sistema para la gestión del servicio de alimentación

**Grupo 23**

## Requisitos

- Python 3.14.4
- Poetry

## Levantar el proyecto

1. Instalar las dependencias:

```bash
poetry install
```

2. Pararse en la carpeta `admin`.

3. Iniciar el servidor en modo desarrollo:

```bash
poetry run flask --app 'web:create_app' run --debug
```

## Cargar datos de prueba

Con la base de datos de desarrollo configurada, ejecutar:

```bash
poetry run flask --app 'web:create_app' seed-db
```

El comando crea las tablas faltantes y agrega datos de demostración sin borrar
los registros existentes. Se puede volver a ejecutar sin duplicar esos datos.
El usuario de demostración es `demo@example.com` y su contraseña es `demo1234`.

## Modelo de la base de datos

### Modelo conceptual

![Ceonceptual](modelo%20conceptual%20v3.jpg "Modelo Conceptual")

### Modelo lógico

![Modelo Lógico](modelo%20lógico%20v3.jpg "Modelo Lógico")

### Modelo físico

![Modelo Físico](modelo%20físico%20v3.jpg "Modelo Físico")
