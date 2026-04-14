"""
controllers/class_controller.py
Lógica de negocio para la gestión de Clases Grupales.
"""

from models.class_model import (
    insert_new_group_class, select_all_active_group_classes,
    select_group_class_by_id, update_existing_group_class,
    deactivate_group_class_by_id, check_class_has_available_capacity
)
from models.trainer_model import check_trainer_schedule_conflict


def register_new_group_class(connection, nombre_clase, id_entrenador,
                              horario, duracion_minutos, cupo_maximo):
    """
    Registra una nueva clase grupal.
    Regla: entrenador no puede tener dos clases en el mismo horario.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    if not nombre_clase or not id_entrenador or not horario:
        return False, "Nombre, entrenador y horario son obligatorios."

    try:
        duracion_minutos = int(duracion_minutos)
        cupo_maximo = int(cupo_maximo)
    except (ValueError, TypeError):
        return False, "Duración y cupo máximo deben ser números enteros."

    if cupo_maximo <= 0:
        return False, "El cupo máximo debe ser mayor a 0."

    # Regla: entrenador sin conflicto de horario
    has_conflict = check_trainer_schedule_conflict(connection, id_entrenador, horario)
    if has_conflict:
        return False, "El entrenador ya tiene una clase asignada en ese horario."

    new_id = insert_new_group_class(connection, nombre_clase.strip(), id_entrenador,
                                    horario, duracion_minutos, cupo_maximo)
    if new_id:
        return True, f"Clase '{nombre_clase}' registrada con ID #{new_id}."
    return False, "Error al registrar la clase grupal."


def get_all_active_group_classes(connection):
    """Obtiene todas las clases grupales activas."""
    return select_all_active_group_classes(connection)


def get_group_class_detail(connection, class_id):
    """Obtiene el detalle de una clase grupal."""
    return select_group_class_by_id(connection, class_id)


def modify_group_class(connection, class_id, nombre_clase, id_entrenador,
                        horario, duracion_minutos, cupo_maximo):
    """
    Modifica una clase grupal existente.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    if not nombre_clase or not id_entrenador or not horario:
        return False, "Nombre, entrenador y horario son obligatorios."

    try:
        duracion_minutos = int(duracion_minutos)
        cupo_maximo = int(cupo_maximo)
    except (ValueError, TypeError):
        return False, "Duración y cupo deben ser enteros."

    # Verificar conflicto de horario excluyendo esta clase
    has_conflict = check_trainer_schedule_conflict(connection, id_entrenador,
                                                   horario, exclude_class_id=class_id)
    if has_conflict:
        return False, "El entrenador ya tiene otra clase en ese horario."

    success = update_existing_group_class(connection, class_id, nombre_clase.strip(),
                                          id_entrenador, horario,
                                          duracion_minutos, cupo_maximo)
    if success:
        return True, "Clase grupal actualizada correctamente."
    return False, "Error al actualizar la clase grupal."


def remove_group_class(connection, class_id):
    """
    Desactiva una clase grupal.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    current_class = select_group_class_by_id(connection, class_id)
    if not current_class:
        return False, "La clase seleccionada no existe."

    success = deactivate_group_class_by_id(connection, class_id)
    if success:
        return True, "Clase grupal eliminada correctamente."
    return False, "Error al eliminar la clase."


def verify_class_capacity(connection, class_id):
    """
    Verifica si la clase tiene cupo disponible.
    Retorna (True, None) si hay cupo, o (False, mensaje) si está llena.
    """
    has_capacity = check_class_has_available_capacity(connection, class_id)
    if not has_capacity:
        return False, "La clase ha alcanzado su cupo máximo."
    return True, None
