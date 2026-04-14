"""
controllers/trainer_controller.py
Lógica de negocio para la gestión de Entrenadores.
"""

from models.trainer_model import (
    insert_new_trainer, select_all_active_trainers,
    select_trainer_by_id, update_existing_trainer,
    deactivate_trainer_by_id, check_trainer_schedule_conflict
)


def register_new_trainer(connection, nombre, apellido, cedula,
                          telefono, correo, especialidad):
    """
    Registra un nuevo entrenador.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    if not nombre or not apellido or not cedula:
        return False, "Nombre, apellido y cédula son obligatorios."

    new_id = insert_new_trainer(connection, nombre.strip(), apellido.strip(),
                                cedula.strip(), telefono, correo, especialidad)
    if new_id:
        return True, f"Entrenador registrado exitosamente con ID #{new_id}."
    return False, "Error al registrar el entrenador. Verifique que la cédula no esté duplicada."


def get_all_active_trainers(connection):
    """Obtiene todos los entrenadores activos."""
    return select_all_active_trainers(connection)


def get_trainer_detail(connection, trainer_id):
    """Obtiene el detalle de un entrenador por ID."""
    return select_trainer_by_id(connection, trainer_id)


def modify_trainer_data(connection, trainer_id, nombre, apellido, cedula,
                         telefono, correo, especialidad):
    """
    Modifica los datos de un entrenador.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    if not nombre or not apellido or not cedula:
        return False, "Nombre, apellido y cédula son obligatorios."

    current_trainer = select_trainer_by_id(connection, trainer_id)
    if not current_trainer:
        return False, "El entrenador seleccionado no existe."

    success = update_existing_trainer(connection, trainer_id, nombre.strip(),
                                      apellido.strip(), cedula.strip(),
                                      telefono, correo, especialidad)
    if success:
        return True, "Datos del entrenador actualizados correctamente."
    return False, "Error al actualizar el entrenador."


def remove_trainer(connection, trainer_id):
    """
    Desactiva un entrenador.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    current_trainer = select_trainer_by_id(connection, trainer_id)
    if not current_trainer:
        return False, "El entrenador no existe o ya fue eliminado."

    success = deactivate_trainer_by_id(connection, trainer_id)
    if success:
        return True, "Entrenador eliminado correctamente."
    return False, "Error al eliminar el entrenador."


def validate_trainer_schedule(connection, trainer_id, horario, exclude_class_id=None):
    """
    Valida que un entrenador no tenga conflicto de horario.
    Retorna (True, None) si es válido, o (False, mensaje) si hay conflicto.
    """
    has_conflict = check_trainer_schedule_conflict(connection, trainer_id,
                                                   horario, exclude_class_id)
    if has_conflict:
        return False, "El entrenador ya tiene una clase asignada en ese horario."
    return True, None
