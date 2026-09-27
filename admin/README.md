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

## Modelo de la base de datos

### Modelo conceptual

![Modelo conceptual](modelo%20conceptual.jpg)

### Modelo lógico

![Modelo lógico](modelo%20logico.jpg)

### Modelo físico

![Modelo físico](modelo%20fisico.jpg)
