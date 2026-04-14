from config.database_connection import (
    fetch_all_records, fetch_one_record,
    execute_query, get_last_inserted_id
)


def insert_new_attendance_record(connection, id_cliente, id_clase):
   
    query = """
        INSERT INTO asistencias (id_cliente, id_clase)
        VALUES (%s, %s)
    """
    return get_last_inserted_id(connection, query, (id_cliente, id_clase))


def select_all_attendance_records_with_details(connection):
    """Retorna todos los registros de asistencia con datos de cliente y clase."""
    query = """
        SELECT a.id_asistencia,
               c.nombre AS nombre_cliente, c.apellido AS apellido_cliente,
               cg.nombre_clase, a.fecha_asistencia
        FROM asistencias a
        JOIN clientes c ON a.id_cliente = c.id_cliente
        JOIN clases_grupales cg ON a.id_clase = cg.id_clase
        ORDER BY a.fecha_asistencia DESC
        LIMIT 500
    """
    return fetch_all_records(connection, query)


def select_attendance_by_id(connection, attendance_id):
    """Retorna un registro de asistencia por su ID."""
    query = "SELECT * FROM asistencias WHERE id_asistencia = %s"
    return fetch_one_record(connection, query, (attendance_id,))


def delete_attendance_record_by_id(connection, attendance_id):
    """Elimina un registro de asistencia."""
    return execute_query(connection, "DELETE FROM asistencias WHERE id_asistencia = %s",
                         (attendance_id,))


def select_attendance_count_by_client_and_date_range(connection,
                                                      fecha_inicio, fecha_fin):
    """
    Retorna el conteo de asistencias por cliente en un rango de fechas.
    Usado para reportes.
    """
    query = """
        SELECT c.id_cliente, c.nombre, c.apellido, c.cedula,
               COUNT(a.id_asistencia) AS total_asistencias
        FROM clientes c
        LEFT JOIN asistencias a ON c.id_cliente = a.id_cliente
            AND DATE(a.fecha_asistencia) BETWEEN %s AND %s
        WHERE c.activo = 1
        GROUP BY c.id_cliente, c.nombre, c.apellido, c.cedula
        HAVING total_asistencias > 0
        ORDER BY total_asistencias DESC
    """
    return fetch_all_records(connection, query, (fecha_inicio, fecha_fin))


def check_duplicate_attendance_on_same_day(connection, id_cliente, id_clase):
    
    query = """
        SELECT COUNT(*) AS total FROM asistencias
        WHERE id_cliente = %s AND id_clase = %s
          AND DATE(fecha_asistencia) = CURDATE()
    """
    result = fetch_one_record(connection, query, (id_cliente, id_clase))
    return result and result["total"] > 0
