"""
models/trainer_model.py
Funciones de acceso a datos para la entidad Entrenador.
"""

from config.database_connection import (
    fetch_all_records, fetch_one_record,
    execute_query, get_last_inserted_id
)


def insert_new_trainer(connection, nombre, apellido, cedula,
                       telefono, correo, especialidad):
    """Inserta un nuevo entrenador en la base de datos."""
    query = """
        INSERT INTO entrenadores (nombre, apellido, cedula, telefono, correo, especialidad)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    return get_last_inserted_id(connection, query,
                                (nombre, apellido, cedula, telefono, correo, especialidad))


def select_all_active_trainers(connection):
    """Retorna todos los entrenadores activos."""
    query = """
        SELECT id_entrenador, nombre, apellido, cedula,
               telefono, correo, especialidad, creado_en
        FROM entrenadores
        WHERE activo = 1
        ORDER BY apellido, nombre
    """
    return fetch_all_records(connection, query)


def select_trainer_by_id(connection, trainer_id):
    """Retorna un entrenador por su ID."""
    query = "SELECT * FROM entrenadores WHERE id_entrenador = %s AND activo = 1"
    return fetch_one_record(connection, query, (trainer_id,))


def update_existing_trainer(connection, trainer_id, nombre, apellido, cedula,
                             telefono, correo, especialidad):
    """Actualiza los datos de un entrenador."""
    query = """
        UPDATE entrenadores
        SET nombre=%s, apellido=%s, cedula=%s, telefono=%s,
            correo=%s, especialidad=%s
        WHERE id_entrenador=%s AND activo=1
    """
    return execute_query(connection, query,
                         (nombre, apellido, cedula, telefono,
                          correo, especialidad, trainer_id))


def deactivate_trainer_by_id(connection, trainer_id):
    """Desactiva (baja lógica) un entrenador."""
    query = "UPDATE entrenadores SET activo = 0 WHERE id_entrenador = %s"
    return execute_query(connection, query, (trainer_id,))


def check_trainer_schedule_conflict(connection, trainer_id, horario, exclude_class_id=None):
    """
    Verifica si un entrenador ya tiene una clase asignada en ese horario.
    Retorna True si hay conflicto.
    """
    if exclude_class_id:
        query = """
            SELECT COUNT(*) as total FROM clases_grupales
            WHERE id_entrenador = %s AND horario = %s
              AND activo = 1 AND id_clase != %s
        """
        result = fetch_one_record(connection, query, (trainer_id, horario, exclude_class_id))
    else:
        query = """
            SELECT COUNT(*) as total FROM clases_grupales
            WHERE id_entrenador = %s AND horario = %s AND activo = 1
        """
        result = fetch_one_record(connection, query, (trainer_id, horario))

    return result and result["total"] > 0
