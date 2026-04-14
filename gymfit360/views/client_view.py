"""
views/client_view.py
Interfaz gráfica para la gestión de Clientes en GymFit360.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from controllers.client_controller import (
    register_new_client, get_all_active_clients,
    modify_client_data, remove_client, search_clients
)


def open_client_management_window(connection):
    """Abre la ventana de gestión de clientes."""
    window = tk.Toplevel()
    window.title("GymFit360 — Gestión de Clientes")
    window.geometry("980x600")
    window.configure(bg="#f0f0f0")

    # Estado interno de la vista
    selected_client_id = [None]

    # ===================== FUNCIONES INTERNAS =====================

    def load_and_display_all_clients():
        """Carga y muestra todos los clientes en el Treeview."""
        clear_treeview_rows(treeview_clients)
        clients = get_all_active_clients(connection)
        for client in clients:
            treeview_clients.insert("", "end", values=(
                client["id_cliente"],
                client["nombre"],
                client["apellido"],
                client["cedula"],
                client["telefono"] or "",
                client["correo"] or "",
                str(client["fecha_nacimiento"]) if client["fecha_nacimiento"] else "",
                client["direccion"] or ""
            ))
        label_count.config(text=f"Total clientes: {len(clients)}")

    def search_and_filter_clients():
        """Filtra los clientes según el término de búsqueda."""
        search_term = entry_search.get().strip()
        clear_treeview_rows(treeview_clients)
        clients = search_clients(connection, search_term)
        for client in clients:
            treeview_clients.insert("", "end", values=(
                client["id_cliente"],
                client["nombre"],
                client["apellido"],
                client["cedula"],
                client["telefono"] or "",
                client["correo"] or "",
                "",
                ""
            ))
        label_count.config(text=f"Resultados: {len(clients)}")

    def on_treeview_row_selected(event):
        """Carga los datos del cliente seleccionado en el formulario."""
        selected_items = treeview_clients.selection()
        if not selected_items:
            return
        row_values = treeview_clients.item(selected_items[0], "values")
        selected_client_id[0] = int(row_values[0])
        fill_form_with_values(row_values)

    def fill_form_with_values(values):
        """Rellena el formulario con los valores de la fila seleccionada."""
        entry_nombre.delete(0, tk.END)
        entry_nombre.insert(0, values[1])
        entry_apellido.delete(0, tk.END)
        entry_apellido.insert(0, values[2])
        entry_cedula.delete(0, tk.END)
        entry_cedula.insert(0, values[3])
        entry_telefono.delete(0, tk.END)
        entry_telefono.insert(0, values[4])
        entry_correo.delete(0, tk.END)
        entry_correo.insert(0, values[5])
        entry_fecha_nacimiento.delete(0, tk.END)
        entry_fecha_nacimiento.insert(0, values[6])
        entry_direccion.delete(0, tk.END)
        entry_direccion.insert(0, values[7])

    def clear_form_fields():
        """Limpia todos los campos del formulario."""
        selected_client_id[0] = None
        for entry in [entry_nombre, entry_apellido, entry_cedula,
                      entry_telefono, entry_correo, entry_fecha_nacimiento,
                      entry_direccion]:
            entry.delete(0, tk.END)
        treeview_clients.selection_remove(treeview_clients.selection())

    def collect_form_data():
        """Recopila y retorna los datos del formulario."""
        return {
            "nombre":           entry_nombre.get().strip(),
            "apellido":         entry_apellido.get().strip(),
            "cedula":           entry_cedula.get().strip(),
            "telefono":         entry_telefono.get().strip(),
            "correo":           entry_correo.get().strip(),
            "fecha_nacimiento": entry_fecha_nacimiento.get().strip() or None,
            "direccion":        entry_direccion.get().strip(),
        }

    def handle_register_new_client():
        """Maneja el registro de un nuevo cliente."""
        data = collect_form_data()
        success, message = register_new_client(
            connection,
            data["nombre"], data["apellido"], data["cedula"],
            data["telefono"], data["correo"],
            data["fecha_nacimiento"], data["direccion"]
        )
        if success:
            messagebox.showinfo("Éxito", message)
            clear_form_fields()
            load_and_display_all_clients()
        else:
            messagebox.showerror("Error", message)

    def handle_update_existing_client():
        """Maneja la actualización de un cliente existente."""
        if not selected_client_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione un cliente para modificar.")
            return
        if not messagebox.askyesno("Confirmar", "¿Desea guardar los cambios en este cliente?"):
            return
        data = collect_form_data()
        success, message = modify_client_data(
            connection, selected_client_id[0],
            data["nombre"], data["apellido"], data["cedula"],
            data["telefono"], data["correo"],
            data["fecha_nacimiento"], data["direccion"]
        )
        if success:
            messagebox.showinfo("Éxito", message)
            clear_form_fields()
            load_and_display_all_clients()
        else:
            messagebox.showerror("Error", message)

    def handle_delete_selected_client():
        """Maneja la eliminación de un cliente seleccionado."""
        if not selected_client_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione un cliente para eliminar.")
            return
        nombre = entry_nombre.get()
        if not messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Está seguro de eliminar al cliente '{nombre}'?\nEsta acción no se puede deshacer."
        ):
            return
        success, message = remove_client(connection, selected_client_id[0])
        if success:
            messagebox.showinfo("Éxito", message)
            clear_form_fields()
            load_and_display_all_clients()
        else:
            messagebox.showerror("Error", message)

    # ===================== LAYOUT =====================

    # Panel izquierdo: lista
    frame_left = tk.Frame(window, bg="#f0f0f0", padx=8, pady=8)
    frame_left.pack(side="left", fill="both", expand=True)

    frame_search = tk.Frame(frame_left, bg="#f0f0f0")
    frame_search.pack(fill="x", pady=(0, 6))
    tk.Label(frame_search, text="Buscar:", bg="#f0f0f0").pack(side="left")
    entry_search = tk.Entry(frame_search, width=28)
    entry_search.pack(side="left", padx=4)
    tk.Button(frame_search, text="Buscar",
              command=search_and_filter_clients).pack(side="left", padx=2)
    tk.Button(frame_search, text="Mostrar todos",
              command=load_and_display_all_clients).pack(side="left", padx=2)

    # Treeview
    columns = ("ID", "Nombre", "Apellido", "Cédula", "Teléfono",
                "Correo", "Nac.", "Dirección")
    treeview_clients = ttk.Treeview(frame_left, columns=columns,
                                    show="headings", height=22)
    col_widths = [40, 100, 100, 90, 85, 140, 90, 140]
    for col, width in zip(columns, col_widths):
        treeview_clients.heading(col, text=col)
        treeview_clients.column(col, width=width, anchor="w")

    scrollbar_vertical = ttk.Scrollbar(frame_left, orient="vertical",
                                       command=treeview_clients.yview)
    treeview_clients.configure(yscrollcommand=scrollbar_vertical.set)
    treeview_clients.pack(side="left", fill="both", expand=True)
    scrollbar_vertical.pack(side="left", fill="y")

    treeview_clients.bind("<<TreeviewSelect>>", on_treeview_row_selected)

    label_count = tk.Label(frame_left, text="", bg="#f0f0f0", anchor="w")
    label_count.pack(fill="x")

    # Panel derecho: formulario
    frame_right = tk.Frame(window, bg="#e8e8e8", padx=14, pady=14,
                           relief="groove", bd=2)
    frame_right.pack(side="right", fill="y", padx=8, pady=8)

    tk.Label(frame_right, text="Datos del Cliente",
             font=("Arial", 11, "bold"), bg="#e8e8e8").pack(pady=(0, 10))

    form_fields = [
        ("Nombre *",           "entry_nombre"),
        ("Apellido *",         "entry_apellido"),
        ("Cédula *",           "entry_cedula"),
        ("Teléfono",           "entry_telefono"),
        ("Correo",             "entry_correo"),
        ("Fecha Nac. (YYYY-MM-DD)", "entry_fecha_nacimiento"),
        ("Dirección",          "entry_direccion"),
    ]

    form_entries = {}
    for label_text, var_name in form_fields:
        row_frame = tk.Frame(frame_right, bg="#e8e8e8")
        row_frame.pack(fill="x", pady=3)
        tk.Label(row_frame, text=label_text, width=22, anchor="w",
                 bg="#e8e8e8").pack(side="left")
        entry = tk.Entry(row_frame, width=22)
        entry.pack(side="left")
        form_entries[var_name] = entry

    entry_nombre           = form_entries["entry_nombre"]
    entry_apellido         = form_entries["entry_apellido"]
    entry_cedula           = form_entries["entry_cedula"]
    entry_telefono         = form_entries["entry_telefono"]
    entry_correo           = form_entries["entry_correo"]
    entry_fecha_nacimiento = form_entries["entry_fecha_nacimiento"]
    entry_direccion        = form_entries["entry_direccion"]

    tk.Frame(frame_right, bg="#e8e8e8", height=10).pack()

    btn_data = [
        ("Registrar Nuevo",  handle_register_new_client,  "green"),
        ("Guardar Cambios",  handle_update_existing_client, "blue"),
        ("Eliminar Cliente", handle_delete_selected_client, "red"),
        ("Limpiar Formulario", clear_form_fields, "gray"),
    ]
    for btn_text, btn_command, btn_color in btn_data:
        tk.Button(frame_right, text=btn_text, width=22,
                  fg=btn_color, pady=4,
                  command=btn_command).pack(pady=3)

    # Cargar datos iniciales
    load_and_display_all_clients()


def clear_treeview_rows(treeview_widget):
    """Elimina todas las filas del Treeview."""
    for row in treeview_widget.get_children():
        treeview_widget.delete(row)
