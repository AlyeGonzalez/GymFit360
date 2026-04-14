"""
controllers/client_controller.py
Lógica de negocio para la gestión de Clientes.
"""

from models.client_model import (
    insert_new_client, select_all_active_clients,
    select_client_by_id, select_client_by_cedula,
    update_existing_client, deactivate_client_by_id,
    search_clients_by_name_or_cedula
)


def register_new_client(connection, nombre, apellido, cedula, telefono,
                         correo, fecha_nacimiento, direccion):
    """
    Registra un nuevo cliente con validaciones de negocio.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    if not nombre or not apellido or not cedula:
        return False, "Nombre, apellido y cédula son obligatorios."

    existing_client = select_client_by_cedula(connection, cedula)
    if existing_client:
        return False, f"Ya existe un cliente registrado con la cédula '{cedula}'."

    new_id = insert_new_client(connection, nombre.strip(), apellido.strip(),
                               cedula.strip(), telefono, correo,
                               fecha_nacimiento or None, direccion)
    if new_id:
        return True, f"Cliente registrado exitosamente con ID #{new_id}."
    return False, "Error al registrar el cliente en la base de datos."


def get_all_active_clients(connection):
    """Obtiene todos los clientes activos."""
    return select_all_active_clients(connection)


def get_client_detail(connection, client_id):
    """Obtiene el detalle de un cliente por ID."""
    return select_client_by_id(connection, client_id)


def modify_client_data(connection, client_id, nombre, apellido, cedula,
                       telefono, correo, fecha_nacimiento, direccion):
    """
    Modifica los datos de un cliente existente.
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    if not nombre or not apellido or not cedula:
        return False, "Nombre, apellido y cédula son obligatorios."

    current_client = select_client_by_id(connection, client_id)
    if not current_client:
        return False, "El cliente seleccionado no existe o fue desactivado."

    # Verificar cédula duplicada en otro cliente
    existing = select_client_by_cedula(connection, cedula)
    if existing and existing["id_cliente"] != client_id:
        return False, f"La cédula '{cedula}' pertenece a otro cliente."

    success = update_existing_client(connection, client_id, nombre.strip(),
                                     apellido.strip(), cedula.strip(),
                                     telefono, correo,
                                     fecha_nacimiento or None, direccion)
    if success:
        return True, "Datos del cliente actualizados correctamente."
    return False, "Error al actualizar el cliente."


def remove_client(connection, client_id):
    """
    Desactiva un cliente (baja lógica).
    Retorna (True, mensaje) o (False, mensaje_error).
    """
    current_client = select_client_by_id(connection, client_id)
    if not current_client:
        return False, "El cliente no existe o ya fue eliminado."

    success = deactivate_client_by_id(connection, client_id)
    if success:
        return True, "Cliente eliminado correctamente."
    return False, "Error al eliminar el cliente."


def search_clients(connection, search_term):
    """Busca clientes por nombre, apellido o cédula."""
    if not search_term or len(search_term.strip()) < 2:
        return get_all_active_clients(connection)
    return search_clients_by_name_or_cedula(connection, search_term.strip())
