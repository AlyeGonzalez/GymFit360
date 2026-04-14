"""
views/attendance_view.py
Interfaz gráfica para el registro de Asistencias en GymFit360.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from controllers.attendance_controller import (
    register_client_attendance, get_all_attendance_records,
    remove_attendance_record
)
from controllers.client_controller import get_all_active_clients
from controllers.class_controller import get_all_active_group_classes


def open_attendance_management_window(connection):
    """Abre la ventana de registro de asistencias."""
    window = tk.Toplevel()
    window.title("GymFit360 — Registro de Asistencias")
    window.geometry("1000x600")
    window.configure(bg="#f0f0f0")

    selected_attendance_id = [None]

    def load_and_display_all_attendances():
        clear_treeview_rows(treeview_attendances)
        records = get_all_attendance_records(connection)
        for rec in records:
            treeview_attendances.insert("", "end", values=(
                rec["id_asistencia"],
                rec["nombre_cliente"] + " " + rec["apellido_cliente"],
                rec["nombre_clase"],
                str(rec["fecha_asistencia"])
            ))
        label_count.config(text=f"Total asistencias mostradas: {len(records)}")

    def populate_client_combobox():
        clients = get_all_active_clients(connection)
        combo_client["values"] = [
            f"{c['id_cliente']} - {c['apellido']}, {c['nombre']}"
            for c in clients
        ]
        combo_client.client_ids = [c["id_cliente"] for c in clients]

    def populate_class_combobox():
        classes = get_all_active_group_classes(connection)
        combo_class["values"] = [
            f"{cls['id_clase']} - {cls['nombre_clase']} ({str(cls['horario'])[:16]})"
            for cls in classes
        ]
        combo_class.class_ids = [cls["id_clase"] for cls in classes]

    def on_attendance_selected(event):
        items = treeview_attendances.selection()
        if not items:
            return
        vals = treeview_attendances.item(items[0], "values")
        selected_attendance_id[0] = int(vals[0])

    def handle_register_attendance():
        client_idx = combo_client.current()
        class_idx  = combo_class.current()
        if client_idx < 0:
            messagebox.showwarning("Advertencia", "Seleccione un cliente."); return
        if class_idx < 0:
            messagebox.showwarning("Advertencia", "Seleccione una clase."); return

        id_cliente = combo_client.client_ids[client_idx]
        id_clase   = combo_class.class_ids[class_idx]

        success, message = register_client_attendance(connection, id_cliente, id_clase)
        if success:
            messagebox.showinfo("Éxito", message)
            combo_client.set("")
            combo_class.set("")
            load_and_display_all_attendances()
        else:
            messagebox.showerror("Error de Registro", message)

    def handle_delete_attendance():
        if not selected_attendance_id[0]:
            messagebox.showwarning("Advertencia",
                                   "Seleccione un registro para eliminar."); return
        if not messagebox.askyesno("Confirmar eliminación",
                                   "¿Eliminar este registro de asistencia?"):
            return
        success, message = remove_attendance_record(connection, selected_attendance_id[0])
        if success:
            messagebox.showinfo("Éxito", message)
            selected_attendance_id[0] = None
            load_and_display_all_attendances()
        else:
            messagebox.showerror("Error", message)

    # ---- Layout ----
    frame_left = tk.Frame(window, bg="#f0f0f0", padx=6, pady=6)
    frame_left.pack(side="left", fill="both", expand=True)

    tk.Label(frame_left, text="Registros de Asistencia (últimos 500)",
             font=("Arial", 10, "bold"), bg="#f0f0f0").pack(anchor="w", pady=(0, 4))

    columns = ("ID", "Cliente", "Clase", "Fecha y Hora")
    treeview_attendances = ttk.Treeview(frame_left, columns=columns,
                                        show="headings", height=24)
    for col, w in zip(columns, [50, 220, 220, 160]):
        treeview_attendances.heading(col, text=col)
        treeview_attendances.column(col, width=w, anchor="w")
    sv = ttk.Scrollbar(frame_left, orient="vertical", command=treeview_attendances.yview)
    treeview_attendances.configure(yscrollcommand=sv.set)
    treeview_attendances.pack(side="left", fill="both", expand=True)
    sv.pack(side="left", fill="y")
    treeview_attendances.bind("<<TreeviewSelect>>", on_attendance_selected)

    label_count = tk.Label(frame_left, text="", bg="#f0f0f0", anchor="w")
    label_count.pack(fill="x")

    frame_right = tk.Frame(window, bg="#e8e8e8", padx=14, pady=14,
                           relief="groove", bd=2)
    frame_right.pack(side="right", fill="y", padx=8, pady=8)

    tk.Label(frame_right, text="Registrar Asistencia",
             font=("Arial", 11, "bold"), bg="#e8e8e8").pack(pady=(0, 14))

    def make_combo_row(label_text):
        row = tk.Frame(frame_right, bg="#e8e8e8")
        row.pack(fill="x", pady=5)
        tk.Label(row, text=label_text, width=10, anchor="w", bg="#e8e8e8").pack(side="left")
        combo = ttk.Combobox(row, width=30, state="readonly")
        combo.pack(side="left")
        return combo

    combo_client = make_combo_row("Cliente *")
    combo_class  = make_combo_row("Clase *")

    tk.Label(frame_right,
             text="Nota: Se verifica membresía activa\ny cupo disponible automáticamente.",
             font=("Arial", 8), bg="#e8e8e8", fg="#555",
             justify="left").pack(pady=6, anchor="w")

    tk.Frame(frame_right, bg="#e8e8e8", height=8).pack()
    tk.Button(frame_right, text="Registrar Asistencia", width=24,
              fg="green", pady=5,
              command=handle_register_attendance).pack(pady=4)
    tk.Button(frame_right, text="Eliminar Registro Seleccionado",
              width=24, fg="red", pady=5,
              command=handle_delete_attendance).pack(pady=4)
    tk.Button(frame_right, text="Actualizar Lista", width=24,
              command=load_and_display_all_attendances).pack(pady=4)
    tk.Button(frame_right, text="Recargar Combos", width=24,
              command=lambda: [populate_client_combobox(),
                               populate_class_combobox()]).pack(pady=4)

    populate_client_combobox()
    populate_class_combobox()
    load_and_display_all_attendances()


def clear_treeview_rows(treeview_widget):
    for row in treeview_widget.get_children():
        treeview_widget.delete(row)
