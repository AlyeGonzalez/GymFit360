"""
views/class_view.py
Interfaz gráfica para la gestión de Clases Grupales en GymFit360.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from controllers.class_controller import (
    register_new_group_class, get_all_active_group_classes,
    modify_group_class, remove_group_class
)
from controllers.trainer_controller import get_all_active_trainers


def open_class_management_window(connection):
    """Abre la ventana de gestión de clases grupales."""
    window = tk.Toplevel()
    window.title("GymFit360 — Clases Grupales")
    window.geometry("1020px" if False else "1020x600")
    window.geometry("1020x600")
    window.configure(bg="#f0f0f0")

    selected_class_id = [None]

    def load_and_display_all_classes():
        clear_treeview_rows(treeview_classes)
        classes = get_all_active_group_classes(connection)
        for cls in classes:
            trainer_name = f"{cls['nombre_entrenador']} {cls['apellido_entrenador']}"
            treeview_classes.insert("", "end", values=(
                cls["id_clase"],
                cls["nombre_clase"],
                trainer_name,
                str(cls["horario"]),
                cls["duracion_minutos"],
                cls["cupo_maximo"],
                cls["cupo_actual"]
            ))
        label_count.config(text=f"Total clases: {len(classes)}")

    def populate_trainer_combobox():
        trainers = get_all_active_trainers(connection)
        combo_trainer["values"] = [
            f"{t['id_entrenador']} - {t['apellido']}, {t['nombre']}"
            for t in trainers
        ]
        combo_trainer.trainer_ids = [t["id_entrenador"] for t in trainers]

    def on_class_selected(event):
        items = treeview_classes.selection()
        if not items:
            return
        vals = treeview_classes.item(items[0], "values")
        selected_class_id[0] = int(vals[0])
        entry_nombre_clase.delete(0, tk.END); entry_nombre_clase.insert(0, vals[1])
        entry_horario.delete(0, tk.END); entry_horario.insert(0, vals[3])
        entry_duracion.delete(0, tk.END); entry_duracion.insert(0, vals[4])
        entry_cupo_maximo.delete(0, tk.END); entry_cupo_maximo.insert(0, vals[5])

    def clear_class_form():
        selected_class_id[0] = None
        for e in [entry_nombre_clase, entry_horario, entry_duracion, entry_cupo_maximo]:
            e.delete(0, tk.END)
        combo_trainer.set("")
        treeview_classes.selection_remove(treeview_classes.selection())

    def get_selected_trainer_id():
        idx = combo_trainer.current()
        if idx < 0:
            return None
        return combo_trainer.trainer_ids[idx]

    def handle_register_new_class():
        trainer_id = get_selected_trainer_id()
        if not trainer_id:
            messagebox.showwarning("Advertencia", "Seleccione un entrenador."); return
        success, message = register_new_group_class(
            connection,
            entry_nombre_clase.get(), trainer_id,
            entry_horario.get(), entry_duracion.get(), entry_cupo_maximo.get()
        )
        if success:
            messagebox.showinfo("Éxito", message); clear_class_form()
            load_and_display_all_classes()
        else:
            messagebox.showerror("Error", message)

    def handle_update_existing_class():
        if not selected_class_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione una clase para modificar.")
            return
        if not messagebox.askyesno("Confirmar", "¿Guardar cambios en esta clase?"):
            return
        trainer_id = get_selected_trainer_id()
        if not trainer_id:
            messagebox.showwarning("Advertencia", "Seleccione un entrenador."); return
        success, message = modify_group_class(
            connection, selected_class_id[0],
            entry_nombre_clase.get(), trainer_id,
            entry_horario.get(), entry_duracion.get(), entry_cupo_maximo.get()
        )
        if success:
            messagebox.showinfo("Éxito", message); clear_class_form()
            load_and_display_all_classes()
        else:
            messagebox.showerror("Error", message)

    def handle_delete_selected_class():
        if not selected_class_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione una clase para eliminar.")
            return
        nombre = entry_nombre_clase.get()
        if not messagebox.askyesno("Confirmar eliminación",
                                   f"¿Eliminar la clase '{nombre}'?"):
            return
        success, message = remove_group_class(connection, selected_class_id[0])
        if success:
            messagebox.showinfo("Éxito", message); clear_class_form()
            load_and_display_all_classes()
        else:
            messagebox.showerror("Error", message)

    # ---- Layout ----
    frame_left = tk.Frame(window, bg="#f0f0f0", padx=6, pady=6)
    frame_left.pack(side="left", fill="both", expand=True)

    columns = ("ID", "Nombre Clase", "Entrenador", "Horario",
                "Duración (min)", "Cupo Máx.", "Cupo Actual")
    treeview_classes = ttk.Treeview(frame_left, columns=columns, show="headings", height=24)
    for col, w in zip(columns, [40, 160, 160, 150, 100, 90, 90]):
        treeview_classes.heading(col, text=col)
        treeview_classes.column(col, width=w, anchor="w")
    sv = ttk.Scrollbar(frame_left, orient="vertical", command=treeview_classes.yview)
    treeview_classes.configure(yscrollcommand=sv.set)
    treeview_classes.pack(side="left", fill="both", expand=True)
    sv.pack(side="left", fill="y")
    treeview_classes.bind("<<TreeviewSelect>>", on_class_selected)

    label_count = tk.Label(frame_left, text="", bg="#f0f0f0", anchor="w")
    label_count.pack(fill="x")

    frame_right = tk.Frame(window, bg="#e8e8e8", padx=14, pady=14,
                           relief="groove", bd=2)
    frame_right.pack(side="right", fill="y", padx=8, pady=8)

    tk.Label(frame_right, text="Datos de la Clase",
             font=("Arial", 11, "bold"), bg="#e8e8e8").pack(pady=(0, 10))

    def make_row(label_text):
        row = tk.Frame(frame_right, bg="#e8e8e8")
        row.pack(fill="x", pady=3)
        tk.Label(row, text=label_text, width=20, anchor="w", bg="#e8e8e8").pack(side="left")
        e = tk.Entry(row, width=24)
        e.pack(side="left")
        return e

    entry_nombre_clase = make_row("Nombre Clase *")

    row_trainer = tk.Frame(frame_right, bg="#e8e8e8")
    row_trainer.pack(fill="x", pady=3)
    tk.Label(row_trainer, text="Entrenador *", width=20, anchor="w",
             bg="#e8e8e8").pack(side="left")
    combo_trainer = ttk.Combobox(row_trainer, width=26, state="readonly")
    combo_trainer.pack(side="left")

    entry_horario    = make_row("Horario * (YYYY-MM-DD HH:MM)")
    entry_duracion   = make_row("Duración (min) *")
    entry_cupo_maximo = make_row("Cupo Máximo *")

    tk.Label(frame_right, text="Formato horario: 2025-06-15 08:00",
             font=("Arial", 8), bg="#e8e8e8", fg="#666").pack()

    tk.Frame(frame_right, bg="#e8e8e8", height=10).pack()
    for txt, cmd, col in [
        ("Registrar Clase",   handle_register_new_class,      "green"),
        ("Guardar Cambios",   handle_update_existing_class,   "blue"),
        ("Eliminar Clase",    handle_delete_selected_class,   "red"),
        ("Limpiar",           clear_class_form,               "gray"),
        ("Recargar Entrenadores", populate_trainer_combobox,  "black"),
    ]:
        tk.Button(frame_right, text=txt, width=22, fg=col,
                  pady=4, command=cmd).pack(pady=3)

    populate_trainer_combobox()
    load_and_display_all_classes()


def clear_treeview_rows(treeview_widget):
    for row in treeview_widget.get_children():
        treeview_widget.delete(row)
