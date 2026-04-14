"""
controllers/attendance_controller.py
Lógica de negocio para el registro de Asistencias.
"""

from models.attendance_model import (
    insert_new_attendance_record, select_all_attendance_records_with_details,
    select_attendance_by_id, delete_attendance_record_by_id,
    select_attendance_count_by_client_and_date_range,
    check_duplicate_attendance_on_same_day
)
from models.membership_model import select_active_membership_by_client
from models.class_model import (
    check_class_has_available_capacity,
    increment_class_current_capacity,
    decrement_class_current_capacity
)


def register_client_attendance(connection, id_cliente, id_clase):
    """
    Registra la asistencia de un cliente a una clase grupal.
    Reglas:
      - El cliente debe tener membresía activa.
      - La clase no puede superar el cupo máximo.
      - No se registra asistencia duplicada en el mismo día.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    # Regla: membresía activa requerida
    active_membership = select_active_membership_by_client(connection, id_cliente)
    if not active_membership:
        return False, ("El cliente no tiene membresía activa. "
                       "No se puede registrar la asistencia.")

    # Regla: cupo máximo
    has_capacity = check_class_has_available_capacity(connection, id_clase)
    if not has_capacity:
        return False, "La clase ha alcanzado su cupo máximo permitido."

    # Verificar asistencia duplicada hoy
    is_duplicate = check_duplicate_attendance_on_same_day(connection, id_cliente, id_clase)
    if is_duplicate:
        return False, "El cliente ya tiene asistencia registrada hoy en esta clase."

    # Registrar asistencia
    new_id = insert_new_attendance_record(connection, id_cliente, id_clase)
    if not new_id:
        return False, "Error al registrar la asistencia."

    # Actualizar cupo de la clase
    increment_class_current_capacity(connection, id_clase)

    return True, f"Asistencia registrada correctamente (ID #{new_id})."


def get_all_attendance_records(connection):
    """Obtiene todos los registros de asistencia con detalles."""
    return select_all_attendance_records_with_details(connection)


def remove_attendance_record(connection, attendance_id):
    """
    Elimina un registro de asistencia y libera cupo en la clase.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    attendance = select_attendance_by_id(connection, attendance_id)
    if not attendance:
        return False, "El registro de asistencia no existe."

    id_clase = attendance["id_clase"]
    success = delete_attendance_record_by_id(connection, attendance_id)
    if success:
        decrement_class_current_capacity(connection, id_clase)
        return True, "Registro de asistencia eliminado correctamente."
    return False, "Error al eliminar el registro de asistencia."


def generate_attendance_report_by_date_range(connection, fecha_inicio, fecha_fin):
    """
    Genera reporte de asistencias por cliente en un rango de fechas.
    Retorna (True, registros) o (False, mensaje_error).
    """
    if not fecha_inicio or not fecha_fin:
        return False, "Debe indicar fecha de inicio y fecha de fin."

    if fecha_inicio > fecha_fin:
        return False, "La fecha de inicio no puede ser posterior a la fecha de fin."

    records = select_attendance_count_by_client_and_date_range(
        connection, fecha_inicio, fecha_fin
    )
    return True, records
