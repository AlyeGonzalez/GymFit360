"""
models/evaluation_model.py
Funciones de acceso a datos para Evaluaciones Fisicas.
"""

from config.database_connection import (
    fetch_all_records, fetch_one_record,
    execute_query, get_last_inserted_id
)


def insert_new_physical_evaluation(connection, id_cliente, id_entrenador,
                                    fecha, peso_kg, talla_cm, imc,
                                    porcentaje_grasa, porcentaje_musculo,
                                    presion_arterial, frecuencia_cardiaca,
                                    flexibilidad, resistencia, observaciones):
    """Inserta una nueva evaluacion fisica."""
    query = """
        INSERT INTO evaluaciones_fisicas
            (id_cliente, id_entrenador, fecha_evaluacion, peso_kg, talla_cm,
             imc, porcentaje_grasa, porcentaje_musculo, presion_arterial,
             frecuencia_cardiaca_reposo, flexibilidad_cm, resistencia_nivel,
             observaciones)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """
    return get_last_inserted_id(connection, query,
        (id_cliente, id_entrenador, fecha, peso_kg, talla_cm,
         imc, porcentaje_grasa, porcentaje_musculo, presion_arterial,
         frecuencia_cardiaca, flexibilidad, resistencia, observaciones))


def select_all_evaluations_with_details(connection):
    """Retorna todas las evaluaciones con nombre de cliente y entrenador."""
    query = """
        SELECT e.id_evaluacion,
               c.nombre AS nombre_cliente, c.apellido AS apellido_cliente,
               c.cedula,
               CONCAT(t.nombre,' ',t.apellido) AS entrenador,
               e.fecha_evaluacion, e.peso_kg, e.talla_cm, e.imc,
               e.porcentaje_grasa, e.porcentaje_musculo,
               e.presion_arterial, e.frecuencia_cardiaca_reposo,
               e.flexibilidad_cm, e.resistencia_nivel, e.observaciones
        FROM evaluaciones_fisicas e
        JOIN clientes    c ON e.id_cliente    = c.id_cliente
        LEFT JOIN entrenadores t ON e.id_entrenador = t.id_entrenador
        ORDER BY e.fecha_evaluacion DESC
    """
    return fetch_all_records(connection, query)


def select_evaluations_by_client(connection, id_cliente):
    """Retorna el historial de evaluaciones de un cliente especifico."""
    query = """
        SELECT e.id_evaluacion,
               CONCAT(t.nombre,' ',t.apellido) AS entrenador,
               e.fecha_evaluacion, e.peso_kg, e.talla_cm, e.imc,
               e.porcentaje_grasa, e.porcentaje_musculo,
               e.presion_arterial, e.frecuencia_cardiaca_reposo,
               e.flexibilidad_cm, e.resistencia_nivel, e.observaciones
        FROM evaluaciones_fisicas e
        LEFT JOIN entrenadores t ON e.id_entrenador = t.id_entrenador
        WHERE e.id_cliente = %s
        ORDER BY e.fecha_evaluacion DESC
    """
    return fetch_all_records(connection, query, (id_cliente,))


def select_evaluation_by_id(connection, evaluation_id):
    """Retorna una evaluacion por su ID."""
    query = "SELECT * FROM evaluaciones_fisicas WHERE id_evaluacion = %s"
    return fetch_one_record(connection, query, (evaluation_id,))


def update_existing_evaluation(connection, evaluation_id, id_entrenador,
                                fecha, peso_kg, talla_cm, imc,
                                porcentaje_grasa, porcentaje_musculo,
                                presion_arterial, frecuencia_cardiaca,
                                flexibilidad, resistencia, observaciones):
    """Actualiza una evaluacion existente."""
    query = """
        UPDATE evaluaciones_fisicas
        SET id_entrenador=%s, fecha_evaluacion=%s, peso_kg=%s, talla_cm=%s,
            imc=%s, porcentaje_grasa=%s, porcentaje_musculo=%s,
            presion_arterial=%s, frecuencia_cardiaca_reposo=%s,
            flexibilidad_cm=%s, resistencia_nivel=%s, observaciones=%s
        WHERE id_evaluacion=%s
    """
    return execute_query(connection, query,
        (id_entrenador, fecha, peso_kg, talla_cm, imc,
         porcentaje_grasa, porcentaje_musculo, presion_arterial,
         frecuencia_cardiaca, flexibilidad, resistencia,
         observaciones, evaluation_id))


def delete_evaluation_by_id(connection, evaluation_id):
    """Elimina una evaluacion fisica."""
    return execute_query(connection,
        "DELETE FROM evaluaciones_fisicas WHERE id_evaluacion = %s",
        (evaluation_id,))


def select_latest_evaluation_by_client(connection, id_cliente):
    """Retorna la evaluacion mas reciente de un cliente."""
    query = """
        SELECT * FROM evaluaciones_fisicas
        WHERE id_cliente = %s
        ORDER BY fecha_evaluacion DESC
        LIMIT 1
    """
    return fetch_one_record(connection, query, (id_cliente,))