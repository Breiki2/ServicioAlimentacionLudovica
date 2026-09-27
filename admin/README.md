Sistema para la gestión del servicio de alimentación
grupo 23 - 

## Requisitos

- Python 3.14.4
- Poetry 

## levantar el proyecto

1. Instalar las dependencias:

 - poetry install

Para iniciar el servidor en modo desarrollo:
parado en la carpeta admin

poetry run flask --app 'web:create_app' run --debug