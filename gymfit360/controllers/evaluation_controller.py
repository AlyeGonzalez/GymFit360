"""
controllers/evaluation_controller.py
Logica de negocio para Evaluaciones Fisicas.
"""

from models.evaluation_model import (
    insert_new_physical_evaluation, select_all_evaluations_with_details,
    select_evaluations_by_client, select_evaluation_by_id,
    update_existing_evaluation, delete_evaluation_by_id
)
from models.client_model import select_client_by_id


def calculate_imc(peso_kg, talla_cm):
    """Calcula el IMC a partir del peso en kg y talla en cm."""
    try:
        peso  = float(peso_kg)
        talla = float(talla_cm) / 100  # convertir a metros
        if talla <= 0:
            return None
        imc = round(peso / (talla ** 2), 2)
        return imc
    except (ValueError, TypeError, ZeroDivisionError):
        return None


def get_imc_category(imc):
    """Retorna la categoria del IMC como texto."""
    if imc is None:
        return "Sin datos"
    if imc < 18.5:
        return "Bajo peso"
    elif imc < 25.0:
        return "Normal"
    elif imc < 30.0:
        return "Sobrepeso"
    else:
        return "Obesidad"


def register_new_physical_evaluation(connection, id_cliente, id_entrenador,
                                      fecha, peso_kg, talla_cm,
                                      porcentaje_grasa, porcentaje_musculo,
                                      presion_arterial, frecuencia_cardiaca,
                                      flexibilidad, resistencia, observaciones):
    """
    Registra una nueva evaluacion fisica.
    Calcula el IMC automaticamente.
    """
    if not id_cliente:
        return False, "Debe seleccionar un cliente."
    if not fecha:
        return False, "La fecha de evaluacion es obligatoria."

    client = select_client_by_id(connection, id_cliente)
    if not client:
        return False, "El cliente seleccionado no existe."

    try:
        peso_kg  = float(peso_kg)  if peso_kg  else None
        talla_cm = float(talla_cm) if talla_cm else None
    except (ValueError, TypeError):
        return False, "Peso y talla deben ser valores numericos."

    # Calcular IMC automaticamente si hay peso y talla
    imc = calculate_imc(peso_kg, talla_cm) if peso_kg and talla_cm else None

    # Convertir opcionales a None si estan vacios
    def optional_float(val):
        try:
            return float(val) if val and str(val).strip() else None
        except (ValueError, TypeError):
            return None

    def optional_int(val):
        try:
            return int(val) if val and str(val).strip() else None
        except (ValueError, TypeError):
            return None

    new_id = insert_new_physical_evaluation(
        connection, id_cliente,
        id_entrenador if id_entrenador else None,
        fecha, peso_kg, talla_cm, imc,
        optional_float(porcentaje_grasa),
        optional_float(porcentaje_musculo),
        presion_arterial or None,
        optional_int(frecuencia_cardiaca),
        optional_float(flexibilidad),
        resistencia or None,
        observaciones or None
    )

    if new_id:
        imc_txt = f" | IMC calculado: {imc} ({get_imc_category(imc)})" if imc else ""
        return True, f"Evaluacion registrada con ID #{new_id}.{imc_txt}"
    return False, "Error al registrar la evaluacion."


def get_all_evaluations(connection):
    """Obtiene todas las evaluaciones con detalles."""
    return select_all_evaluations_with_details(connection)


def get_client_evaluation_history(connection, id_cliente):
    """Obtiene el historial de evaluaciones de un cliente."""
    return select_evaluations_by_client(connection, id_cliente)


def modify_physical_evaluation(connection, evaluation_id, id_entrenador,
                                fecha, peso_kg, talla_cm,
                                porcentaje_grasa, porcentaje_musculo,
                                presion_arterial, frecuencia_cardiaca,
                                flexibilidad, resistencia, observaciones):
    """Modifica una evaluacion existente."""
    if not evaluation_id:
        return False, "Seleccione una evaluacion para modificar."

    try:
        peso_kg  = float(peso_kg)  if peso_kg  else None
        talla_cm = float(talla_cm) if talla_cm else None
    except (ValueError, TypeError):
        return False, "Peso y talla deben ser numericos."

    imc = calculate_imc(peso_kg, talla_cm) if peso_kg and talla_cm else None

    def opt_f(v):
        try: return float(v) if v and str(v).strip() else None
        except: return None
    def opt_i(v):
        try: return int(v) if v and str(v).strip() else None
        except: return None

    success = update_existing_evaluation(
        connection, evaluation_id,
        id_entrenador if id_entrenador else None,
        fecha, peso_kg, talla_cm, imc,
        opt_f(porcentaje_grasa), opt_f(porcentaje_musculo),
        presion_arterial or None, opt_i(frecuencia_cardiaca),
        opt_f(flexibilidad), resistencia or None, observaciones or None
    )
    if success:
        return True, "Evaluacion actualizada correctamente."
    return False, "Error al actualizar la evaluacion."


def remove_physical_evaluation(connection, evaluation_id):
    """Elimina una evaluacion fisica."""
    ev = select_evaluation_by_id(connection, evaluation_id)
    if not ev:
        return False, "La evaluacion seleccionada no existe."
    success = delete_evaluation_by_id(connection, evaluation_id)
    if success:
        return True, "Evaluacion eliminada correctamente."
    return False, "Error al eliminar la evaluacion."