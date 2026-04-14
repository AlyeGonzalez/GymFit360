"""
models/payment_model.py
Funciones de acceso a datos para la entidad Pago.
"""

from config.database_connection import (
    fetch_all_records, fetch_one_record,
    execute_query, get_last_inserted_id
)


def insert_new_payment_record(connection, id_cliente, id_membresia,
                               monto, fecha_pago, metodo_pago, observacion):
    """Registra un nuevo pago en la base de datos."""
    query = """
        INSERT INTO pagos (id_cliente, id_membresia, monto,
                           fecha_pago, metodo_pago, observacion)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    return get_last_inserted_id(connection, query,
                                (id_cliente, id_membresia, monto,
                                 fecha_pago, metodo_pago, observacion))


def select_all_payments_with_details(connection):
    """Retorna todos los pagos con información del cliente y plan."""
    query = """
        SELECT p.id_pago,
               c.nombre AS nombre_cliente, c.apellido AS apellido_cliente,
               c.cedula,
               pm.nombre_plan,
               p.monto, p.fecha_pago, p.metodo_pago, p.observacion
        FROM pagos p
        JOIN clientes c ON p.id_cliente = c.id_cliente
        LEFT JOIN membresias m ON p.id_membresia = m.id_membresia
        LEFT JOIN planes_membresia pm ON m.id_plan = pm.id_plan
        ORDER BY p.fecha_pago DESC
        LIMIT 500
    """
    return fetch_all_records(connection, query)


def select_payment_by_id(connection, payment_id):
    """Retorna un pago por su ID."""
    query = "SELECT * FROM pagos WHERE id_pago = %s"
    return fetch_one_record(connection, query, (payment_id,))


def delete_payment_record_by_id(connection, payment_id):
    """Elimina un pago de la base de datos."""
    return execute_query(connection, "DELETE FROM pagos WHERE id_pago = %s",
                         (payment_id,))


def select_revenue_by_plan_and_date_range(connection, fecha_inicio, fecha_fin):
    """
    Retorna el total de ingresos agrupados por plan de membresía
    en un rango de fechas. Usado para reportes.
    """
    query = """
        SELECT pm.nombre_plan,
               COUNT(p.id_pago) AS cantidad_pagos,
               SUM(p.monto) AS total_ingresos
        FROM pagos p
        JOIN membresias m ON p.id_membresia = m.id_membresia
        JOIN planes_membresia pm ON m.id_plan = pm.id_plan
        WHERE p.fecha_pago BETWEEN %s AND %s
        GROUP BY pm.id_plan, pm.nombre_plan
        ORDER BY total_ingresos DESC
    """
    return fetch_all_records(connection, query, (fecha_inicio, fecha_fin))


def select_payments_by_client_id(connection, id_cliente):
    """Retorna todos los pagos de un cliente específico."""
    query = """
        SELECT p.id_pago, pm.nombre_plan, p.monto,
               p.fecha_pago, p.metodo_pago, p.observacion
        FROM pagos p
        LEFT JOIN membresias m ON p.id_membresia = m.id_membresia
        LEFT JOIN planes_membresia pm ON m.id_plan = pm.id_plan
        WHERE p.id_cliente = %s
        ORDER BY p.fecha_pago DESC
    """
    return fetch_all_records(connection, query, (id_cliente,))
