"""
models/client_model.py
Funciones de acceso a datos para la entidad Cliente.
"""

from config.database_connection import (
    fetch_all_records, fetch_one_record,
    execute_query, get_last_inserted_id
)


def insert_new_client(connection, nombre, apellido, cedula, telefono,
                      correo, fecha_nacimiento, direccion):
    """Inserta un nuevo cliente en la base de datos."""
    query = """
        INSERT INTO clientes (nombre, apellido, cedula, telefono,
                              correo, fecha_nacimiento, direccion)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    return get_last_inserted_id(connection, query,
                                (nombre, apellido, cedula, telefono,
                                 correo, fecha_nacimiento, direccion))


def select_all_active_clients(connection):
    """Retorna todos los clientes activos."""
    query = """
        SELECT id_cliente, nombre, apellido, cedula, telefono,
               correo, fecha_nacimiento, direccion, creado_en
        FROM clientes
        WHERE activo = 1
        ORDER BY apellido, nombre
    """
    return fetch_all_records(connection, query)


def select_client_by_id(connection, client_id):
    """Retorna un cliente por su ID."""
    query = "SELECT * FROM clientes WHERE id_cliente = %s AND activo = 1"
    return fetch_one_record(connection, query, (client_id,))


def select_client_by_cedula(connection, cedula):
    """Retorna un cliente por su número de cédula."""
    query = "SELECT * FROM clientes WHERE cedula = %s AND activo = 1"
    return fetch_one_record(connection, query, (cedula,))


def update_existing_client(connection, client_id, nombre, apellido, cedula,
                            telefono, correo, fecha_nacimiento, direccion):
    """Actualiza los datos de un cliente existente."""
    query = """
        UPDATE clientes
        SET nombre=%s, apellido=%s, cedula=%s, telefono=%s,
            correo=%s, fecha_nacimiento=%s, direccion=%s
        WHERE id_cliente=%s AND activo=1
    """
    return execute_query(connection, query,
                         (nombre, apellido, cedula, telefono,
                          correo, fecha_nacimiento, direccion, client_id))


def deactivate_client_by_id(connection, client_id):
    """Desactiva (baja lógica) un cliente."""
    query = "UPDATE clientes SET activo = 0 WHERE id_cliente = %s"
    return execute_query(connection, query, (client_id,))


def search_clients_by_name_or_cedula(connection, search_term):
    """Busca clientes por nombre, apellido o cédula."""
    like_term = f"%{search_term}%"
    query = """
        SELECT id_cliente, nombre, apellido, cedula, telefono, correo
        FROM clientes
        WHERE activo = 1
          AND (nombre LIKE %s OR apellido LIKE %s OR cedula LIKE %s)
        ORDER BY apellido, nombre
    """
    return fetch_all_records(connection, query, (like_term, like_term, like_term))
