"""
controllers/membership_controller.py
Lógica de negocio para Planes de Membresía y Membresías de Clientes.
"""

from datetime import date, timedelta

from models.membership_model import (
    insert_new_membership_plan, select_all_active_membership_plans,
    select_membership_plan_by_id, update_existing_membership_plan,
    deactivate_membership_plan_by_id, insert_new_client_membership,
    select_all_memberships_with_details, select_active_membership_by_client,
    check_client_has_active_membership, update_membership_status,
    select_membership_by_id
)
from models.client_model import select_client_by_id


# ---- Planes de membresía ----

def register_new_membership_plan(connection, nombre_plan, descripcion,
                                  duracion_dias, precio):
    """
    Registra un nuevo plan de membresía.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    if not nombre_plan:
        return False, "El nombre del plan es obligatorio."
    try:
        duracion_dias = int(duracion_dias)
        precio = float(precio)
    except (ValueError, TypeError):
        return False, "Duración (días) y precio deben ser valores numéricos."

    if duracion_dias <= 0:
        return False, "La duración debe ser mayor a 0 días."
    if precio <= 0:
        return False, "El precio debe ser mayor a 0."

    new_id = insert_new_membership_plan(connection, nombre_plan.strip(),
                                        descripcion, duracion_dias, precio)
    if new_id:
        return True, f"Plan '{nombre_plan}' registrado con ID #{new_id}."
    return False, "Error al registrar el plan de membresía."


def get_all_active_membership_plans(connection):
    """Obtiene todos los planes de membresía activos."""
    return select_all_active_membership_plans(connection)


def modify_membership_plan(connection, plan_id, nombre_plan, descripcion,
                            duracion_dias, precio):
    """
    Modifica un plan de membresía.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    if not nombre_plan:
        return False, "El nombre del plan es obligatorio."
    try:
        duracion_dias = int(duracion_dias)
        precio = float(precio)
    except (ValueError, TypeError):
        return False, "Duración y precio deben ser numéricos."

    success = update_existing_membership_plan(connection, plan_id, nombre_plan.strip(),
                                              descripcion, duracion_dias, precio)
    if success:
        return True, "Plan de membresía actualizado correctamente."
    return False, "Error al actualizar el plan."


def remove_membership_plan(connection, plan_id):
    """
    Desactiva un plan de membresía.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    success = deactivate_membership_plan_by_id(connection, plan_id)
    if success:
        return True, "Plan de membresía eliminado correctamente."
    return False, "Error al eliminar el plan."


# ---- Membresías de clientes ----

def assign_membership_to_client(connection, id_cliente, id_plan, fecha_inicio_str):
    """
    Asigna una membresía a un cliente.
    Regla de negocio: un cliente no puede tener dos membresías activas.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    # Verificar que el cliente existe
    client = select_client_by_id(connection, id_cliente)
    if not client:
        return False, "El cliente seleccionado no existe."

    # Verificar que el plan existe
    plan = select_membership_plan_by_id(connection, id_plan)
    if not plan:
        return False, "El plan seleccionado no existe."

    # Regla de negocio: no puede tener dos membresías activas
    if check_client_has_active_membership(connection, id_cliente):
        return False, ("El cliente ya tiene una membresía activa. "
                       "Cancele la membresía actual antes de asignar una nueva.")

    # Calcular fecha de fin
    try:
        if isinstance(fecha_inicio_str, str):
            fecha_inicio = date.fromisoformat(fecha_inicio_str)
        else:
            fecha_inicio = fecha_inicio_str
    except (ValueError, TypeError):
        return False, "Formato de fecha de inicio inválido. Use YYYY-MM-DD."

    fecha_fin = fecha_inicio + timedelta(days=plan["duracion_dias"])

    new_id = insert_new_client_membership(connection, id_cliente, id_plan,
                                          fecha_inicio, fecha_fin)
    if new_id:
        return True, (f"Membresía asignada correctamente. "
                      f"Vigente hasta: {fecha_fin.strftime('%d/%m/%Y')}.")
    return False, "Error al registrar la membresía."


def get_all_memberships_with_details(connection):
    """Obtiene todas las membresías con detalles."""
    return select_all_memberships_with_details(connection)


def cancel_client_membership(connection, membership_id):
    """
    Cancela una membresía de cliente.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    membership = select_membership_by_id(connection, membership_id)
    if not membership:
        return False, "La membresía seleccionada no existe."

    success = update_membership_status(connection, membership_id, "cancelada")
    if success:
        return True, "Membresía cancelada correctamente."
    return False, "Error al cancelar la membresía."


def get_client_active_membership(connection, id_cliente):
    """Retorna la membresía activa del cliente si existe."""
    return select_active_membership_by_client(connection, id_cliente)
