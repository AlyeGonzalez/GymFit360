"""
controllers/payment_controller.py
Lógica de negocio para el registro de Pagos.
"""

from models.payment_model import (
    insert_new_payment_record, select_all_payments_with_details,
    select_payment_by_id, delete_payment_record_by_id,
    select_revenue_by_plan_and_date_range
)
from models.client_model import select_client_by_id


def register_new_payment(connection, id_cliente, id_membresia,
                          monto, fecha_pago, metodo_pago, observacion):
    """
    Registra un nuevo pago.
    Regla: el cliente debe existir en la base de datos.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    # Regla: cliente debe existir
    client = select_client_by_id(connection, id_cliente)
    if not client:
        return False, "No se puede registrar el pago: el cliente no existe."

    try:
        monto = float(monto)
    except (ValueError, TypeError):
        return False, "El monto debe ser un valor numérico."

    if monto <= 0:
        return False, "El monto del pago debe ser mayor a 0."

    if not fecha_pago:
        return False, "La fecha de pago es obligatoria."

    if not metodo_pago:
        return False, "Debe seleccionar un método de pago."

    new_id = insert_new_payment_record(connection, id_cliente,
                                       id_membresia or None,
                                       monto, fecha_pago,
                                       metodo_pago, observacion)
    if new_id:
        return True, f"Pago registrado correctamente con ID #{new_id}."
    return False, "Error al registrar el pago."


def get_all_payments_with_details(connection):
    """Obtiene todos los pagos con información del cliente y plan."""
    return select_all_payments_with_details(connection)


def remove_payment_record(connection, payment_id):
    """
    Elimina un pago de la base de datos.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    payment = select_payment_by_id(connection, payment_id)
    if not payment:
        return False, "El pago seleccionado no existe."

    success = delete_payment_record_by_id(connection, payment_id)
    if success:
        return True, "Pago eliminado correctamente."
    return False, "Error al eliminar el pago."


def generate_revenue_report_by_plan_and_date_range(connection,
                                                    fecha_inicio, fecha_fin):
    """
    Genera reporte de ingresos por tipo de plan en un período.
    Retorna (True, registros) o (False, mensaje_error).
    """
    if not fecha_inicio or not fecha_fin:
        return False, "Debe indicar fecha de inicio y fecha de fin."

    if fecha_inicio > fecha_fin:
        return False, "La fecha de inicio no puede ser posterior a la fecha de fin."

    records = select_revenue_by_plan_and_date_range(connection, fecha_inicio, fecha_fin)
    return True, records
