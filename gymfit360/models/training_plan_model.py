"""
models/training_plan_model.py
Funciones de acceso a datos para Planes de Entrenamiento Personalizados.
"""

from config.database_connection import (
    fetch_all_records, fetch_one_record,
    execute_query, get_last_inserted_id
)


# ── PLANES DE ENTRENAMIENTO ───────────────────────────────────

def insert_new_training_plan(connection, id_cliente, id_entrenador,
                              nombre_plan, objetivo, nivel_dificultad,
                              duracion_semanas, dias_por_semana,
                              fecha_inicio, observaciones):
    """Inserta un nuevo plan de entrenamiento personalizado."""
    query = """
        INSERT INTO planes_entrenamiento
            (id_cliente, id_entrenador, nombre_plan, objetivo,
             nivel_dificultad, duracion_semanas, dias_por_semana,
             fecha_inicio, estado, observaciones)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'activo',%s)
    """
    return get_last_inserted_id(connection, query,
        (id_cliente, id_entrenador, nombre_plan, objetivo,
         nivel_dificultad, duracion_semanas, dias_por_semana,
         fecha_inicio, observaciones))


def select_all_training_plans_with_details(connection):
    """Retorna todos los planes con datos de cliente y entrenador."""
    query = """
        SELECT p.id_plan_entrenamiento,
               c.nombre AS nombre_cliente, c.apellido AS apellido_cliente,
               c.cedula,
               CONCAT(t.nombre,' ',t.apellido) AS entrenador,
               p.nombre_plan, p.objetivo, p.nivel_dificultad,
               p.duracion_semanas, p.dias_por_semana,
               p.fecha_inicio, p.estado, p.observaciones
        FROM planes_entrenamiento p
        JOIN clientes    c ON p.id_cliente    = c.id_cliente
        LEFT JOIN entrenadores t ON p.id_entrenador = t.id_entrenador
        ORDER BY p.fecha_inicio DESC
    """
    return fetch_all_records(connection, query)


def select_training_plans_by_client(connection, id_cliente):
    """Retorna todos los planes de entrenamiento de un cliente."""
    query = """
        SELECT p.id_plan_entrenamiento,
               CONCAT(t.nombre,' ',t.apellido) AS entrenador,
               p.nombre_plan, p.objetivo, p.nivel_dificultad,
               p.duracion_semanas, p.dias_por_semana,
               p.fecha_inicio, p.estado, p.observaciones
        FROM planes_entrenamiento p
        LEFT JOIN entrenadores t ON p.id_entrenador = t.id_entrenador
        WHERE p.id_cliente = %s
        ORDER BY p.fecha_inicio DESC
    """
    return fetch_all_records(connection, query, (id_cliente,))


def select_training_plan_by_id(connection, plan_id):
    """Retorna un plan de entrenamiento por su ID."""
    query = "SELECT * FROM planes_entrenamiento WHERE id_plan_entrenamiento = %s"
    return fetch_one_record(connection, query, (plan_id,))


def update_existing_training_plan(connection, plan_id, id_entrenador,
                                   nombre_plan, objetivo, nivel_dificultad,
                                   duracion_semanas, dias_por_semana,
                                   fecha_inicio, estado, observaciones):
    """Actualiza un plan de entrenamiento."""
    query = """
        UPDATE planes_entrenamiento
        SET id_entrenador=%s, nombre_plan=%s, objetivo=%s,
            nivel_dificultad=%s, duracion_semanas=%s, dias_por_semana=%s,
            fecha_inicio=%s, estado=%s, observaciones=%s
        WHERE id_plan_entrenamiento=%s
    """
    return execute_query(connection, query,
        (id_entrenador, nombre_plan, objetivo, nivel_dificultad,
         duracion_semanas, dias_por_semana, fecha_inicio,
         estado, observaciones, plan_id))


def delete_training_plan_by_id(connection, plan_id):
    """Elimina un plan de entrenamiento y sus ejercicios."""
    return execute_query(connection,
        "DELETE FROM planes_entrenamiento WHERE id_plan_entrenamiento = %s",
        (plan_id,))


# ── EJERCICIOS DEL PLAN ───────────────────────────────────────

def insert_exercise_to_plan(connection, id_plan_entrenamiento, nombre_ejercicio,
                             grupo_muscular, series, repeticiones,
                             peso_kg, descanso_segundos, dia_semana, orden, notas):
    """Agrega un ejercicio a un plan de entrenamiento."""
    query = """
        INSERT INTO ejercicios_plan
            (id_plan_entrenamiento, nombre_ejercicio, grupo_muscular,
             series, repeticiones, peso_kg, descanso_segundos,
             dia_semana, orden, notas)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """
    return get_last_inserted_id(connection, query,
        (id_plan_entrenamiento, nombre_ejercicio, grupo_muscular,
         series, repeticiones, peso_kg, descanso_segundos,
         dia_semana, orden, notas))


def select_exercises_by_plan(connection, id_plan_entrenamiento):
    """Retorna todos los ejercicios de un plan ordenados por dia y orden."""
    query = """
        SELECT id_ejercicio_plan, nombre_ejercicio, grupo_muscular,
               series, repeticiones, peso_kg, descanso_segundos,
               dia_semana, orden, notas
        FROM ejercicios_plan
        WHERE id_plan_entrenamiento = %s
        ORDER BY dia_semana, orden
    """
    return fetch_all_records(connection, query, (id_plan_entrenamiento,))


def select_exercise_by_id(connection, exercise_id):
    """Retorna un ejercicio por su ID."""
    query = "SELECT * FROM ejercicios_plan WHERE id_ejercicio_plan = %s"
    return fetch_one_record(connection, query, (exercise_id,))


def update_existing_exercise(connection, exercise_id, nombre_ejercicio,
                              grupo_muscular, series, repeticiones,
                              peso_kg, descanso_segundos, dia_semana, orden, notas):
    """Actualiza un ejercicio del plan."""
    query = """
        UPDATE ejercicios_plan
        SET nombre_ejercicio=%s, grupo_muscular=%s, series=%s,
            repeticiones=%s, peso_kg=%s, descanso_segundos=%s,
            dia_semana=%s, orden=%s, notas=%s
        WHERE id_ejercicio_plan=%s
    """
    return execute_query(connection, query,
        (nombre_ejercicio, grupo_muscular, series, repeticiones,
         peso_kg, descanso_segundos, dia_semana, orden, notas, exercise_id))


def delete_exercise_by_id(connection, exercise_id):
    """Elimina un ejercicio del plan."""
    return execute_query(connection,
        "DELETE FROM ejercicios_plan WHERE id_ejercicio_plan = %s",
        (exercise_id,))