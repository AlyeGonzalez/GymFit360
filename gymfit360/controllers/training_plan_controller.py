"""
controllers/training_plan_controller.py
Logica de negocio para Planes de Entrenamiento Personalizados.
"""

from models.training_plan_model import (
    insert_new_training_plan, select_all_training_plans_with_details,
    select_training_plans_by_client, select_training_plan_by_id,
    update_existing_training_plan, delete_training_plan_by_id,
    insert_exercise_to_plan, select_exercises_by_plan,
    select_exercise_by_id, update_existing_exercise, delete_exercise_by_id
)
from models.client_model import select_client_by_id


# ── PLANES ────────────────────────────────────────────────────

def register_new_training_plan(connection, id_cliente, id_entrenador,
                                nombre_plan, objetivo, nivel_dificultad,
                                duracion_semanas, dias_por_semana,
                                fecha_inicio, observaciones):
    """Registra un nuevo plan de entrenamiento personalizado."""
    if not id_cliente:
        return False, "Debe seleccionar un cliente."
    if not nombre_plan or not nombre_plan.strip():
        return False, "El nombre del plan es obligatorio."
    if not objetivo or not objetivo.strip():
        return False, "El objetivo del plan es obligatorio."
    if not fecha_inicio:
        return False, "La fecha de inicio es obligatoria."

    client = select_client_by_id(connection, id_cliente)
    if not client:
        return False, "El cliente seleccionado no existe."

    try:
        duracion_semanas = int(duracion_semanas) if duracion_semanas else 4
        dias_por_semana  = int(dias_por_semana)  if dias_por_semana  else 3
    except (ValueError, TypeError):
        return False, "Duracion y dias deben ser numeros enteros."

    if duracion_semanas <= 0:
        return False, "La duracion debe ser mayor a 0 semanas."
    if not (1 <= dias_por_semana <= 7):
        return False, "Los dias por semana deben estar entre 1 y 7."

    new_id = insert_new_training_plan(
        connection, id_cliente,
        id_entrenador if id_entrenador else None,
        nombre_plan.strip(), objetivo.strip(),
        nivel_dificultad or "intermedio",
        duracion_semanas, dias_por_semana,
        fecha_inicio, observaciones or None
    )
    if new_id:
        return True, f"Plan '{nombre_plan}' registrado con ID #{new_id}."
    return False, "Error al registrar el plan de entrenamiento."


def get_all_training_plans(connection):
    """Obtiene todos los planes con detalles."""
    return select_all_training_plans_with_details(connection)


def get_client_training_plans(connection, id_cliente):
    """Obtiene los planes de un cliente especifico."""
    return select_training_plans_by_client(connection, id_cliente)


def modify_training_plan(connection, plan_id, id_entrenador, nombre_plan,
                          objetivo, nivel_dificultad, duracion_semanas,
                          dias_por_semana, fecha_inicio, estado, observaciones):
    """Modifica un plan de entrenamiento."""
    if not nombre_plan or not nombre_plan.strip():
        return False, "El nombre del plan es obligatorio."

    try:
        duracion_semanas = int(duracion_semanas) if duracion_semanas else 4
        dias_por_semana  = int(dias_por_semana)  if dias_por_semana  else 3
    except (ValueError, TypeError):
        return False, "Duracion y dias deben ser enteros."

    success = update_existing_training_plan(
        connection, plan_id,
        id_entrenador if id_entrenador else None,
        nombre_plan.strip(), objetivo, nivel_dificultad,
        duracion_semanas, dias_por_semana,
        fecha_inicio, estado or "activo", observaciones or None
    )
    if success:
        return True, "Plan actualizado correctamente."
    return False, "Error al actualizar el plan."


def remove_training_plan(connection, plan_id):
    """Elimina un plan y todos sus ejercicios."""
    plan = select_training_plan_by_id(connection, plan_id)
    if not plan:
        return False, "El plan seleccionado no existe."
    success = delete_training_plan_by_id(connection, plan_id)
    if success:
        return True, "Plan de entrenamiento eliminado correctamente."
    return False, "Error al eliminar el plan."


# ── EJERCICIOS ────────────────────────────────────────────────

def add_exercise_to_training_plan(connection, id_plan, nombre_ejercicio,
                                   grupo_muscular, series, repeticiones,
                                   peso_kg, descanso_segundos,
                                   dia_semana, orden, notas):
    """Agrega un ejercicio a un plan."""
    if not id_plan:
        return False, "Seleccione un plan primero."
    if not nombre_ejercicio or not nombre_ejercicio.strip():
        return False, "El nombre del ejercicio es obligatorio."

    plan = select_training_plan_by_id(connection, id_plan)
    if not plan:
        return False, "El plan seleccionado no existe."

    try:
        series      = int(series)      if series      else 3
        repeticiones= int(repeticiones) if repeticiones else 10
        dia_semana  = int(dia_semana)   if dia_semana   else 1
        orden       = int(orden)        if orden        else 1
    except (ValueError, TypeError):
        return False, "Series, repeticiones, dia y orden deben ser enteros."

    def opt_f(v):
        try: return float(v) if v and str(v).strip() else None
        except: return None
    def opt_i(v):
        try: return int(v) if v and str(v).strip() else None
        except: return None

    new_id = insert_exercise_to_plan(
        connection, id_plan, nombre_ejercicio.strip(),
        grupo_muscular or None, series, repeticiones,
        opt_f(peso_kg), opt_i(descanso_segundos),
        dia_semana, orden, notas or None
    )
    if new_id:
        return True, f"Ejercicio '{nombre_ejercicio}' agregado con ID #{new_id}."
    return False, "Error al agregar el ejercicio."


def get_exercises_for_plan(connection, id_plan):
    """Obtiene todos los ejercicios de un plan."""
    return select_exercises_by_plan(connection, id_plan)


def modify_exercise(connection, exercise_id, nombre_ejercicio, grupo_muscular,
                    series, repeticiones, peso_kg, descanso_segundos,
                    dia_semana, orden, notas):
    """Modifica un ejercicio del plan."""
    if not nombre_ejercicio or not nombre_ejercicio.strip():
        return False, "El nombre del ejercicio es obligatorio."

    try:
        series       = int(series)       if series       else 3
        repeticiones = int(repeticiones)  if repeticiones else 10
        dia_semana   = int(dia_semana)    if dia_semana   else 1
        orden        = int(orden)         if orden        else 1
    except (ValueError, TypeError):
        return False, "Series, repeticiones, dia y orden deben ser enteros."

    def opt_f(v):
        try: return float(v) if v and str(v).strip() else None
        except: return None
    def opt_i(v):
        try: return int(v) if v and str(v).strip() else None
        except: return None

    success = update_existing_exercise(
        connection, exercise_id, nombre_ejercicio.strip(),
        grupo_muscular or None, series, repeticiones,
        opt_f(peso_kg), opt_i(descanso_segundos),
        dia_semana, orden, notas or None
    )
    if success:
        return True, "Ejercicio actualizado correctamente."
    return False, "Error al actualizar el ejercicio."


def remove_exercise(connection, exercise_id):
    """Elimina un ejercicio del plan."""
    ex = select_exercise_by_id(connection, exercise_id)
    if not ex:
        return False, "El ejercicio seleccionado no existe."
    success = delete_exercise_by_id(connection, exercise_id)
    if success:
        return True, "Ejercicio eliminado correctamente."
    return False, "Error al eliminar el ejercicio."