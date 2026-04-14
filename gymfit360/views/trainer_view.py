"""
views/trainer_view.py
Interfaz gráfica para la gestión de Entrenadores en GymFit360.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from controllers.trainer_controller import (
    register_new_trainer, get_all_active_trainers,
    modify_trainer_data, remove_trainer
)


def open_trainer_management_window(connection):
    """Abre la ventana de gestión de entrenadores."""
    window = tk.Toplevel()
    window.title("GymFit360 — Gestión de Entrenadores")
    window.geometry("940x580")
    window.configure(bg="#f0f0f0")

    selected_trainer_id = [None]

    def load_and_display_all_trainers():
        clear_treeview_rows(treeview_trainers)
        trainers = get_all_active_trainers(connection)
        for trainer in trainers:
            treeview_trainers.insert("", "end", values=(
                trainer["id_entrenador"],
                trainer["nombre"],
                trainer["apellido"],
                trainer["cedula"],
                trainer["telefono"] or "",
                trainer["correo"] or "",
                trainer["especialidad"] or ""
            ))
        label_count.config(text=f"Total entrenadores: {len(trainers)}")

    def on_treeview_row_selected(event):
        selected_items = treeview_trainers.selection()
        if not selected_items:
            return
        row_values = treeview_trainers.item(selected_items[0], "values")
        selected_trainer_id[0] = int(row_values[0])
        entry_nombre.delete(0, tk.END); entry_nombre.insert(0, row_values[1])
        entry_apellido.delete(0, tk.END); entry_apellido.insert(0, row_values[2])
        entry_cedula.delete(0, tk.END); entry_cedula.insert(0, row_values[3])
        entry_telefono.delete(0, tk.END); entry_telefono.insert(0, row_values[4])
        entry_correo.delete(0, tk.END); entry_correo.insert(0, row_values[5])
        entry_especialidad.delete(0, tk.END); entry_especialidad.insert(0, row_values[6])

    def clear_form_fields():
        selected_trainer_id[0] = None
        for entry in [entry_nombre, entry_apellido, entry_cedula,
                      entry_telefono, entry_correo, entry_especialidad]:
            entry.delete(0, tk.END)
        treeview_trainers.selection_remove(treeview_trainers.selection())

    def collect_form_data():
        return {
            "nombre":       entry_nombre.get().strip(),
            "apellido":     entry_apellido.get().strip(),
            "cedula":       entry_cedula.get().strip(),
            "telefono":     entry_telefono.get().strip(),
            "correo":       entry_correo.get().strip(),
            "especialidad": entry_especialidad.get().strip(),
        }

    def handle_register_new_trainer():
        data = collect_form_data()
        success, message = register_new_trainer(
            connection, data["nombre"], data["apellido"], data["cedula"],
            data["telefono"], data["correo"], data["especialidad"]
        )
        if success:
            messagebox.showinfo("Éxito", message)
            clear_form_fields()
            load_and_display_all_trainers()
        else:
            messagebox.showerror("Error", message)

    def handle_update_existing_trainer():
        if not selected_trainer_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione un entrenador para modificar.")
            return
        if not messagebox.askyesno("Confirmar", "¿Guardar cambios en este entrenador?"):
            return
        data = collect_form_data()
        success, message = modify_trainer_data(
            connection, selected_trainer_id[0],
            data["nombre"], data["apellido"], data["cedula"],
            data["telefono"], data["correo"], data["especialidad"]
        )
        if success:
            messagebox.showinfo("Éxito", message)
            clear_form_fields()
            load_and_display_all_trainers()
        else:
            messagebox.showerror("Error", message)

    def handle_delete_selected_trainer():
        if not selected_trainer_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione un entrenador para eliminar.")
            return
        nombre = entry_nombre.get()
        if not messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Eliminar al entrenador '{nombre}'?\nEsta acción no se puede deshacer."
        ):
            return
        success, message = remove_trainer(connection, selected_trainer_id[0])
        if success:
            messagebox.showinfo("Éxito", message)
            clear_form_fields()
            load_and_display_all_trainers()
        else:
            messagebox.showerror("Error", message)

    # ---- Layout ----
    frame_left = tk.Frame(window, bg="#f0f0f0", padx=8, pady=8)
    frame_left.pack(side="left", fill="both", expand=True)

    columns = ("ID", "Nombre", "Apellido", "Cédula", "Teléfono", "Correo", "Especialidad")
    treeview_trainers = ttk.Treeview(frame_left, columns=columns, show="headings", height=24)
    col_widths = [40, 110, 110, 90, 90, 140, 130]
    for col, width in zip(columns, col_widths):
        treeview_trainers.heading(col, text=col)
        treeview_trainers.column(col, width=width, anchor="w")

    scrollbar_v = ttk.Scrollbar(frame_left, orient="vertical",
                                command=treeview_trainers.yview)
    treeview_trainers.configure(yscrollcommand=scrollbar_v.set)
    treeview_trainers.pack(side="left", fill="both", expand=True)
    scrollbar_v.pack(side="left", fill="y")
    treeview_trainers.bind("<<TreeviewSelect>>", on_treeview_row_selected)

    label_count = tk.Label(frame_left, text="", bg="#f0f0f0", anchor="w")
    label_count.pack(fill="x")

    frame_right = tk.Frame(window, bg="#e8e8e8", padx=14, pady=14,
                           relief="groove", bd=2)
    frame_right.pack(side="right", fill="y", padx=8, pady=8)

    tk.Label(frame_right, text="Datos del Entrenador",
             font=("Arial", 11, "bold"), bg="#e8e8e8").pack(pady=(0, 10))

    def make_form_row(parent, label_text, width=22):
        row = tk.Frame(parent, bg="#e8e8e8")
        row.pack(fill="x", pady=3)
        tk.Label(row, text=label_text, width=16, anchor="w", bg="#e8e8e8").pack(side="left")
        entry = tk.Entry(row, width=width)
        entry.pack(side="left")
        return entry

    entry_nombre       = make_form_row(frame_right, "Nombre *")
    entry_apellido     = make_form_row(frame_right, "Apellido *")
    entry_cedula       = make_form_row(frame_right, "Cédula *")
    entry_telefono     = make_form_row(frame_right, "Teléfono")
    entry_correo       = make_form_row(frame_right, "Correo")
    entry_especialidad = make_form_row(frame_right, "Especialidad")

    tk.Frame(frame_right, bg="#e8e8e8", height=10).pack()

    for btn_text, btn_cmd, btn_color in [
        ("Registrar Nuevo",    handle_register_new_trainer,    "green"),
        ("Guardar Cambios",    handle_update_existing_trainer, "blue"),
        ("Eliminar Entrenador",handle_delete_selected_trainer, "red"),
        ("Limpiar Formulario", clear_form_fields,              "gray"),
    ]:
        tk.Button(frame_right, text=btn_text, width=22,
                  fg=btn_color, pady=4, command=btn_cmd).pack(pady=3)

    load_and_display_all_trainers()


def clear_treeview_rows(treeview_widget):
    for row in treeview_widget.get_children():
        treeview_widget.delete(row)
