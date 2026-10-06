BEGIN;

CREATE TABLE estados (
	id SERIAL NOT NULL, 
	nombre VARCHAR(50) NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE operaciones (
	id SERIAL NOT NULL, 
	user_id INTEGER NOT NULL, 
	tipo_operacion_id INTEGER NOT NULL, 
	fecha_creacion TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE permisos (
	id SERIAL NOT NULL, 
	descripcion VARCHAR(50) NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE roles (
	id SERIAL NOT NULL, 
	nombre VARCHAR(50) NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE sectores (
	id SERIAL NOT NULL, 
	nombre VARCHAR(50) NOT NULL, 
	descripcion VARCHAR(255), 
	fecha_creacion TIMESTAMP WITH TIME ZONE NOT NULL, 
	fecha_modificacion TIMESTAMP WITH TIME ZONE NOT NULL, 
	fecha_eliminacion TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id)
);

CREATE UNIQUE INDEX uq_sector_nombre_activo ON sectores (nombre) WHERE fecha_eliminacion is NULL;

CREATE TABLE tipos_comida (
	id SERIAL NOT NULL, 
	nombre VARCHAR(50) NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE tipos_menu (
	id SERIAL NOT NULL, 
	nombre VARCHAR(50) NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE tipos_operacion (
	id SERIAL NOT NULL, 
	nombre VARCHAR(50) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (nombre)
);

CREATE TABLE tipos_personal (
	id SERIAL NOT NULL, 
	nombre VARCHAR(50) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (nombre)
);

CREATE TABLE personal (
	id SERIAL NOT NULL, 
	nombre VARCHAR(50) NOT NULL, 
	apellido VARCHAR(50) NOT NULL, 
	tipo_personal_id INTEGER NOT NULL, 
	tipo_menu_id INTEGER NOT NULL, 
	sector_id INTEGER NOT NULL, 
	fecha_creacion TIMESTAMP WITH TIME ZONE NOT NULL, 
	fecha_modificacion TIMESTAMP WITH TIME ZONE NOT NULL, 
	fecha_eliminacion TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(tipo_personal_id) REFERENCES personal (id), 
	FOREIGN KEY(tipo_menu_id) REFERENCES tipos_menu (id), 
	FOREIGN KEY(sector_id) REFERENCES sectores (id)
);

CREATE TABLE users (
	id SERIAL NOT NULL, 
	dni INTEGER NOT NULL, 
	email VARCHAR(255) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	estado BOOLEAN NOT NULL, 
	nombre VARCHAR(50) NOT NULL, 
	apellido VARCHAR(50) NOT NULL, 
	rol_id INTEGER NOT NULL, 
	fecha_creacion TIMESTAMP WITH TIME ZONE NOT NULL, 
	fecha_modificacion TIMESTAMP WITH TIME ZONE NOT NULL, 
	fecha_eliminacion TIMESTAMP WITH TIME ZONE, 
	PRIMARY KEY (id), 
	FOREIGN KEY(rol_id) REFERENCES roles (id)
);

CREATE UNIQUE INDEX uq_user_email_activo ON users (email) WHERE fecha_eliminacion is NULL;

CREATE TABLE entregas (
	id SERIAL NOT NULL, 
	fecha TIMESTAMP WITH TIME ZONE NOT NULL, 
	personal_id INTEGER NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(personal_id) REFERENCES personal (id), 
	FOREIGN KEY(usuario_id) REFERENCES users (id)
);

CREATE TABLE pedidos (
	id SERIAL NOT NULL, 
	fecha_pedido TIMESTAMP WITHOUT TIME ZONE NOT NULL, 
	sector_id INTEGER NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	tipo_comida_id INTEGER NOT NULL, 
	estado_id INTEGER NOT NULL, 
	fecha_eliminacion TIMESTAMP WITH TIME ZONE, 
	fecha_creacion TIMESTAMP WITH TIME ZONE NOT NULL, 
	fecha_modificacion TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(sector_id) REFERENCES sectores (id), 
	FOREIGN KEY(usuario_id) REFERENCES users (id), 
	FOREIGN KEY(tipo_comida_id) REFERENCES tipos_comida (id), 
	FOREIGN KEY(estado_id) REFERENCES estados (id)
);

CREATE TABLE solicitudes (
	id SERIAL NOT NULL, 
	pedido_id INTEGER NOT NULL, 
	personal_id INTEGER NOT NULL, 
	entrega_id INTEGER NOT NULL, 
	tipo_menu_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(pedido_id) REFERENCES pedidos (id), 
	FOREIGN KEY(personal_id) REFERENCES personal (id), 
	FOREIGN KEY(entrega_id) REFERENCES entregas (id), 
	FOREIGN KEY(tipo_menu_id) REFERENCES tipos_menu (id)
);

CREATE TABLE autorizaciones (
	id SERIAL NOT NULL, 
	autorizada BOOLEAN NOT NULL, 
	fecha_autorizacion TIMESTAMP WITHOUT TIME ZONE, 
	solicitud_id INTEGER NOT NULL, 
	user_id INTEGER, 
	PRIMARY KEY (id), 
	FOREIGN KEY(solicitud_id) REFERENCES solicitudes (id), 
	FOREIGN KEY(user_id) REFERENCES users (id)
);

COMMIT;
