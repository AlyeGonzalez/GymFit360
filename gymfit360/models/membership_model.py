"""
models/membership_model.py
Funciones de acceso a datos para planes de membresía y membresías de clientes.
"""

from config.database_connection import (
    fetch_all_records, fetch_one_record,
    execute_query, get_last_inserted_id
)


# ---- Planes de membresía ----

def insert_new_membership_plan(connection, nombre_plan, descripcion,
                                duracion_dias, precio):
    """Inserta un nuevo plan de membresía."""
    query = """
        INSERT INTO planes_membresia (nombre_plan, descripcion, duracion_dias, precio)
        VALUES (%s, %s, %s, %s)
    """
    return get_last_inserted_id(connection, query,
                                (nombre_plan, descripcion, duracion_dias, precio))


def select_all_active_membership_plans(connection):
    """Retorna todos los planes de membresía activos."""
    query = """
        SELECT id_plan, nombre_plan, descripcion, duracion_dias, precio, creado_en
        FROM planes_membresia
        WHERE activo = 1
        ORDER BY nombre_plan
    """
    return fetch_all_records(connection, query)


def select_membership_plan_by_id(connection, plan_id):
    """Retorna un plan de membresía por su ID."""
    query = "SELECT * FROM planes_membresia WHERE id_plan = %s AND activo = 1"
    return fetch_one_record(connection, query, (plan_id,))


def update_existing_membership_plan(connection, plan_id, nombre_plan,
                                     descripcion, duracion_dias, precio):
    """Actualiza un plan de membresía existente."""
    query = """
        UPDATE planes_membresia
        SET nombre_plan=%s, descripcion=%s, duracion_dias=%s, precio=%s
        WHERE id_plan=%s AND activo=1
    """
    return execute_query(connection, query,
                         (nombre_plan, descripcion, duracion_dias, precio, plan_id))


def deactivate_membership_plan_by_id(connection, plan_id):
    """Desactiva un plan de membresía."""
    query = "UPDATE planes_membresia SET activo = 0 WHERE id_plan = %s"
    return execute_query(connection, query, (plan_id,))


# ---- Membresías de clientes ----

def insert_new_client_membership(connection, id_cliente, id_plan,
                                  fecha_inicio, fecha_fin):
    """Registra una nueva membresía para un cliente."""
    query = """
        INSERT INTO membresias (id_cliente, id_plan, fecha_inicio, fecha_fin, estado)
        VALUES (%s, %s, %s, %s, 'activa')
    """
    return get_last_inserted_id(connection, query,
                                (id_cliente, id_plan, fecha_inicio, fecha_fin))


def select_all_memberships_with_details(connection):
    """Retorna todas las membresías con datos de cliente y plan."""
    query = """
        SELECT m.id_membresia, c.nombre, c.apellido, c.cedula,
               p.nombre_plan, m.fecha_inicio, m.fecha_fin, m.estado
        FROM membresias m
        JOIN clientes c ON m.id_cliente = c.id_cliente
        JOIN planes_membresia p ON m.id_plan = p.id_plan
        ORDER BY m.fecha_inicio DESC
    """
    return fetch_all_records(connection, query)


def select_active_membership_by_client(connection, id_cliente):
    """Retorna la membresía activa de un cliente, si existe."""
    query = """
        SELECT m.*, p.nombre_plan, p.precio
        FROM membresias m
        JOIN planes_membresia p ON m.id_plan = p.id_plan
        WHERE m.id_cliente = %s AND m.estado = 'activa'
          AND m.fecha_fin >= CURDATE()
        LIMIT 1
    """
    return fetch_one_record(connection, query, (id_cliente,))


def check_client_has_active_membership(connection, id_cliente, exclude_membership_id=None):
    """
    Verifica si el cliente ya tiene una membresía activa.
    Retorna True si ya tiene una.
    """
    if exclude_membership_id:
        query = """
            SELECT COUNT(*) as total FROM membresias
            WHERE id_cliente = %s AND estado = 'activa'
              AND fecha_fin >= CURDATE() AND id_membresia != %s
        """
        result = fetch_one_record(connection, query, (id_cliente, exclude_membership_id))
    else:
        query = """
            SELECT COUNT(*) as total FROM membresias
            WHERE id_cliente = %s AND estado = 'activa'
              AND fecha_fin >= CURDATE()
        """
        result = fetch_one_record(connection, query, (id_cliente,))

    return result and result["total"] > 0


def update_membership_status(connection, membership_id, new_status):
    """Actualiza el estado de una membresía."""
    query = "UPDATE membresias SET estado = %s WHERE id_membresia = %s"
    return execute_query(connection, query, (new_status, membership_id))


def select_membership_by_id(connection, membership_id):
    """Retorna una membresía por su ID."""
    query = "SELECT * FROM membresias WHERE id_membresia = %s"
    return fetch_one_record(connection, query, (membership_id,))
