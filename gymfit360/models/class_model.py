"""
models/class_model.py
Funciones de acceso a datos para la entidad Clase Grupal.
"""

from config.database_connection import (
    fetch_all_records, fetch_one_record,
    execute_query, get_last_inserted_id
)


def insert_new_group_class(connection, nombre_clase, id_entrenador,
                            horario, duracion_minutos, cupo_maximo):
    """Inserta una nueva clase grupal."""
    query = """
        INSERT INTO clases_grupales
            (nombre_clase, id_entrenador, horario, duracion_minutos, cupo_maximo)
        VALUES (%s, %s, %s, %s, %s)
    """
    return get_last_inserted_id(connection, query,
                                (nombre_clase, id_entrenador, horario,
                                 duracion_minutos, cupo_maximo))


def select_all_active_group_classes(connection):
    """Retorna todas las clases grupales activas con datos del entrenador."""
    query = """
        SELECT cg.id_clase, cg.nombre_clase,
               e.nombre AS nombre_entrenador, e.apellido AS apellido_entrenador,
               cg.horario, cg.duracion_minutos,
               cg.cupo_maximo, cg.cupo_actual, cg.creado_en
        FROM clases_grupales cg
        JOIN entrenadores e ON cg.id_entrenador = e.id_entrenador
        WHERE cg.activo = 1
        ORDER BY cg.horario
    """
    return fetch_all_records(connection, query)


def select_group_class_by_id(connection, class_id):
    """Retorna una clase grupal por su ID."""
    query = "SELECT * FROM clases_grupales WHERE id_clase = %s AND activo = 1"
    return fetch_one_record(connection, query, (class_id,))


def update_existing_group_class(connection, class_id, nombre_clase,
                                 id_entrenador, horario, duracion_minutos, cupo_maximo):
    
    query = """
        UPDATE clases_grupales
        SET nombre_clase=%s, id_entrenador=%s, horario=%s,
            duracion_minutos=%s, cupo_maximo=%s
        WHERE id_clase=%s AND activo=1
    """
    return execute_query(connection, query,
                         (nombre_clase, id_entrenador, horario,
                          duracion_minutos, cupo_maximo, class_id))


def deactivate_group_class_by_id(connection, class_id):
    """Desactiva (baja lógica) una clase grupal."""
    query = "UPDATE clases_grupales SET activo = 0 WHERE id_clase = %s"
    return execute_query(connection, query, (class_id,))


def increment_class_current_capacity(connection, class_id):
    """Incrementa en 1 el cupo actual de una clase."""
    query = """
        UPDATE clases_grupales
        SET cupo_actual = cupo_actual + 1
        WHERE id_clase = %s AND cupo_actual < cupo_maximo
    """
    return execute_query(connection, query, (class_id,))


def decrement_class_current_capacity(connection, class_id):
    """Decrementa en 1 el cupo actual de una clase."""
    query = """
        UPDATE clases_grupales
        SET cupo_actual = GREATEST(cupo_actual - 1, 0)
        WHERE id_clase = %s
    """
    return execute_query(connection, query, (class_id,))


def check_class_has_available_capacity(connection, class_id):
    """
    Verifica si la clase tiene cupo disponible.
    Retorna True si hay cupo.
    """
    query = """
        SELECT (cupo_actual < cupo_maximo) AS tiene_cupo
        FROM clases_grupales
        WHERE id_clase = %s AND activo = 1
    """
    result = fetch_one_record(connection, query, (class_id,))
    return result and result["tiene_cupo"] == 1
