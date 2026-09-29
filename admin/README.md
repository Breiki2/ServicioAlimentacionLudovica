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

![](file:///C:/Proyecto%20de%20Software/Proyecto_Ludovica/admin/modelo%20conceptual%20v2.jpg "modelo conceptual")

### Modelo lógico

![](file:///C:/Proyecto%20de%20Software/Proyecto_Ludovica/admin/modelo%20l%C3%B3gico%20v2.jpg "modelo logico")

### Modelo físico

![](file:///C:/Proyecto%20de%20Software/Proyecto_Ludovica/admin/modelo%20f%C3%ADsico%20v2.jpg "modelo fisico")
