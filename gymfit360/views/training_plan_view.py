"""
views/training_plan_view.py
Planes de Entrenamiento - formulario visible corregido.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from controllers.training_plan_controller import (
    register_new_training_plan, get_all_training_plans,
    modify_training_plan, remove_training_plan,
    add_exercise_to_training_plan, get_exercises_for_plan,
    modify_exercise, remove_exercise
)
from controllers.client_controller  import get_all_active_clients
from controllers.trainer_controller import get_all_active_trainers

NIVELES   = ["principiante", "intermedio", "avanzado"]
OBJETIVOS = ["Perdida de peso", "Ganancia muscular", "Resistencia",
             "Flexibilidad", "Rehabilitacion", "Rendimiento deportivo", "Otro"]
GRUPOS    = ["Pecho", "Espalda", "Hombros", "Biceps", "Triceps",
             "Abdomen", "Cuadriceps", "Isquiotibiales", "Gluteos",
             "Pantorrillas", "Cuerpo completo", "Cardio", "Otro"]
ESTADOS   = ["activo", "completado", "suspendido"]


def open_training_plan_management_window(connection):
    window = tk.Toplevel()
    window.title("GymFit360 — Planes de Entrenamiento Personalizados")
    window.geometry("1400x750")
    window.configure(bg="#f0f0f0")

    notebook = ttk.Notebook(window)
    notebook.pack(fill="both", expand=True, padx=8, pady=8)

    tab_planes     = tk.Frame(notebook, bg="#f0f0f0")
    tab_ejercicios = tk.Frame(notebook, bg="#f0f0f0")
    notebook.add(tab_planes,     text="  Planes de Entrenamiento  ")
    notebook.add(tab_ejercicios, text="  Ejercicios del Plan  ")

    shared_plan_id = [None]
    build_planes_tab(tab_planes, connection, shared_plan_id)
    build_ejercicios_tab(tab_ejercicios, connection, shared_plan_id)


def build_planes_tab(parent, connection, shared_plan_id):
    selected_id = [None]

    def load_all():
        clear_tree(tree)
        plans = get_all_training_plans(connection)
        for p in plans:
            tree.insert("", "end", values=(
                p["id_plan_entrenamiento"],
                f"{p['nombre_cliente']} {p['apellido_cliente']}",
                p["cedula"],
                p["entrenador"] or "—",
                p["nombre_plan"],
                p["objetivo"],
                p["nivel_dificultad"],
                p["duracion_semanas"],
                p["dias_por_semana"],
                str(p["fecha_inicio"])[:10],
                p["estado"].upper(),
            ))
        lbl_count.config(text=f"Total planes: {len(tree.get_children())}")

    def on_select(event):
        items = tree.selection()
        if not items:
            return
        vals = tree.item(items[0], "values")
        selected_id[0]    = int(vals[0])
        shared_plan_id[0] = int(vals[0])
        e_nombre.delete(0, tk.END);   e_nombre.insert(0, vals[4])
        e_duracion.delete(0, tk.END); e_duracion.insert(0, vals[7])
        e_dias.delete(0, tk.END);     e_dias.insert(0, vals[8])
        e_fecha.delete(0, tk.END);    e_fecha.insert(0, vals[9])
        e_observ.delete(0, tk.END)
        combo_obj.set(vals[5])
        combo_nivel.set(vals[6])
        combo_estado.set(vals[10].lower())

    def clear_form():
        selected_id[0] = None
        for e in [e_nombre, e_duracion, e_dias, e_observ]:
            e.delete(0, tk.END)
        e_fecha.delete(0, tk.END)
        e_fecha.insert(0, str(date.today()))
        combo_client.set(""); combo_trainer.set("")
        combo_obj.set(""); combo_nivel.set("intermedio")
        combo_estado.set("activo")
        tree.selection_remove(tree.selection())

    def populate_combos():
        clients  = get_all_active_clients(connection)
        trainers = get_all_active_trainers(connection)
        combo_client["values"]    = [
            f"{c['id_cliente']} - {c['apellido']}, {c['nombre']}"
            for c in clients]
        combo_client.client_ids   = [c["id_cliente"] for c in clients]
        combo_trainer["values"]   = [
            f"{t['id_entrenador']} - {t['apellido']}, {t['nombre']}"
            for t in trainers]
        combo_trainer.trainer_ids = [t["id_entrenador"] for t in trainers]

    def get_ids():
        ci = combo_client.current()
        ti = combo_trainer.current()
        return (combo_client.client_ids[ci]    if ci >= 0 else None,
                combo_trainer.trainer_ids[ti]  if ti >= 0 else None)

    def handle_register():
        id_c, id_t = get_ids()
        success, msg = register_new_training_plan(
            connection, id_c, id_t,
            e_nombre.get(), combo_obj.get(), combo_nivel.get(),
            e_duracion.get(), e_dias.get(),
            e_fecha.get(), e_observ.get()
        )
        if success:
            messagebox.showinfo("Exito", msg); clear_form(); load_all()
        else:
            messagebox.showerror("Error", msg)

    def handle_update():
        if not selected_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione un plan."); return
        if not messagebox.askyesno("Confirmar", "Guardar cambios?"): return
        _, id_t = get_ids()
        success, msg = modify_training_plan(
            connection, selected_id[0], id_t,
            e_nombre.get(), combo_obj.get(), combo_nivel.get(),
            e_duracion.get(), e_dias.get(),
            e_fecha.get(), combo_estado.get(), e_observ.get()
        )
        if success:
            messagebox.showinfo("Exito", msg); clear_form(); load_all()
        else:
            messagebox.showerror("Error", msg)

    def handle_delete():
        if not selected_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione un plan."); return
        if not messagebox.askyesno("Confirmar",
                "Eliminar este plan y TODOS sus ejercicios?"): return
        success, msg = remove_training_plan(connection, selected_id[0])
        if success:
            messagebox.showinfo("Exito", msg); clear_form(); load_all()
        else:
            messagebox.showerror("Error", msg)

    # ── Layout principal con PanedWindow ──
    paned = tk.PanedWindow(parent, orient="horizontal",
                           sashwidth=6, bg="#cccccc")
    paned.pack(fill="both", expand=True, padx=6, pady=6)

    # Panel izquierdo — tabla
    frame_left = tk.Frame(paned, bg="#f0f0f0")
    paned.add(frame_left, minsize=700, stretch="always")

    cols = ("ID","Cliente","Cedula","Entrenador","Nombre Plan",
            "Objetivo","Nivel","Semanas","Dias/Sem","Inicio","Estado")
    tree = ttk.Treeview(frame_left, columns=cols, show="headings", height=24)
    for col, w in zip(cols, [40,140,80,130,140,130,90,65,65,90,80]):
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="w")
    sv = ttk.Scrollbar(frame_left, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sv.set)
    tree.pack(side="left", fill="both", expand=True)
    sv.pack(side="left", fill="y")
    tree.bind("<<TreeviewSelect>>", on_select)

    lbl_count = tk.Label(frame_left, text="", bg="#f0f0f0", anchor="w")
    lbl_count.pack(fill="x")

    # Panel derecho — formulario con ancho FIJO garantizado
    frame_right = tk.Frame(paned, bg="#e8e8e8", padx=16, pady=16)
    paned.add(frame_right, minsize=380, stretch="never")

    tk.Label(frame_right, text="Datos del Plan",
             font=("Arial", 11, "bold"),
             bg="#e8e8e8").grid(row=0, column=0, columnspan=2,
                                pady=(0, 10), sticky="w")

    # Usamos grid para que el panel no colapse
    labels = ["Cliente *", "Entrenador", "Nombre Plan *", "Objetivo *",
              "Nivel", "Duracion (semanas)", "Dias por semana",
              "Fecha Inicio *", "Estado", "Observaciones"]

    widgets = []
    for i, lbl in enumerate(labels, start=1):
        tk.Label(frame_right, text=lbl, anchor="w", width=20,
                 bg="#e8e8e8").grid(row=i, column=0, pady=4, sticky="w")

    # Combos y entries
    combo_client = ttk.Combobox(frame_right, width=26, state="readonly")
    combo_client.grid(row=1, column=1, pady=4, sticky="w")

    combo_trainer = ttk.Combobox(frame_right, width=26, state="readonly")
    combo_trainer.grid(row=2, column=1, pady=4, sticky="w")

    e_nombre = tk.Entry(frame_right, width=28)
    e_nombre.grid(row=3, column=1, pady=4, sticky="w")

    combo_obj = ttk.Combobox(frame_right, width=26, state="readonly",
                              values=OBJETIVOS)
    combo_obj.grid(row=4, column=1, pady=4, sticky="w")

    combo_nivel = ttk.Combobox(frame_right, width=26, state="readonly",
                                values=NIVELES)
    combo_nivel.set("intermedio")
    combo_nivel.grid(row=5, column=1, pady=4, sticky="w")

    e_duracion = tk.Entry(frame_right, width=28)
    e_duracion.grid(row=6, column=1, pady=4, sticky="w")

    e_dias = tk.Entry(frame_right, width=28)
    e_dias.grid(row=7, column=1, pady=4, sticky="w")

    e_fecha = tk.Entry(frame_right, width=28)
    e_fecha.insert(0, str(date.today()))
    e_fecha.grid(row=8, column=1, pady=4, sticky="w")

    combo_estado = ttk.Combobox(frame_right, width=26, state="readonly",
                                 values=ESTADOS)
    combo_estado.set("activo")
    combo_estado.grid(row=9, column=1, pady=4, sticky="w")

    e_observ = tk.Entry(frame_right, width=28)
    e_observ.grid(row=10, column=1, pady=4, sticky="w")

    # Botones
    btns = tk.Frame(frame_right, bg="#e8e8e8")
    btns.grid(row=11, column=0, columnspan=2, pady=12)

    for txt, cmd, col in [
        ("Registrar Plan",  handle_register, "green"),
        ("Guardar Cambios", handle_update,   "blue"),
        ("Eliminar Plan",   handle_delete,   "red"),
        ("Limpiar",         clear_form,      "gray"),
        ("Recargar Combos", populate_combos, "black"),
    ]:
        tk.Button(btns, text=txt, width=26, fg=col, pady=5,
                  command=cmd).pack(pady=3)

    populate_combos()
    load_all()


def build_ejercicios_tab(parent, connection, shared_plan_id):
    selected_ex_id  = [None]
    current_plan_id = [None]

    def load_plans_combo():
        plans = get_all_training_plans(connection)
        combo_plan["values"] = [
            f"{p['id_plan_entrenamiento']} - "
            f"{p['nombre_cliente']} {p['apellido_cliente']} | {p['nombre_plan']}"
            for p in plans
        ]
        combo_plan.plan_ids = [p["id_plan_entrenamiento"] for p in plans]

    def load_exercises():
        idx = combo_plan.current()
        if idx < 0:
            messagebox.showwarning("Advertencia", "Seleccione un plan.")
            return
        current_plan_id[0] = combo_plan.plan_ids[idx]
        clear_tree(tree_ex)
        for ex in get_exercises_for_plan(connection, current_plan_id[0]):
            tree_ex.insert("", "end", values=(
                ex["id_ejercicio_plan"],
                ex["dia_semana"], ex["orden"],
                ex["nombre_ejercicio"],
                ex["grupo_muscular"]    or "—",
                ex["series"],
                ex["repeticiones"],
                ex["peso_kg"]           or "—",
                ex["descanso_segundos"] or "—",
                ex["notas"]             or "—",
            ))
        lbl_ex_count.config(
            text=f"Ejercicios: {len(tree_ex.get_children())}")

    def on_ex_select(event):
        items = tree_ex.selection()
        if not items:
            return
        vals = tree_ex.item(items[0], "values")
        selected_ex_id[0] = int(vals[0])
        e_dia.delete(0, tk.END);       e_dia.insert(0, vals[1])
        e_orden.delete(0, tk.END);     e_orden.insert(0, vals[2])
        e_ex_nombre.delete(0, tk.END); e_ex_nombre.insert(0, vals[3])
        combo_grupo.set(vals[4] if vals[4] != "—" else "")
        e_series.delete(0, tk.END);    e_series.insert(0, vals[5])
        e_reps.delete(0, tk.END);      e_reps.insert(0, vals[6])
        e_peso.delete(0, tk.END)
        e_peso.insert(0, vals[7] if vals[7] != "—" else "")
        e_descanso.delete(0, tk.END)
        e_descanso.insert(0, vals[8] if vals[8] != "—" else "")
        e_notas.delete(0, tk.END)
        e_notas.insert(0, vals[9] if vals[9] != "—" else "")

    def clear_ex_form():
        selected_ex_id[0] = None
        for e in [e_dia, e_orden, e_ex_nombre, e_series,
                  e_reps, e_peso, e_descanso, e_notas]:
            e.delete(0, tk.END)
        combo_grupo.set("")
        tree_ex.selection_remove(tree_ex.selection())

    def handle_add():
        if not current_plan_id[0]:
            messagebox.showwarning("Advertencia", "Cargue un plan primero.")
            return
        success, msg = add_exercise_to_training_plan(
            connection, current_plan_id[0],
            e_ex_nombre.get(), combo_grupo.get(),
            e_series.get(), e_reps.get(),
            e_peso.get(), e_descanso.get(),
            e_dia.get(), e_orden.get(), e_notas.get()
        )
        if success:
            messagebox.showinfo("Exito", msg)
            clear_ex_form(); load_exercises()
        else:
            messagebox.showerror("Error", msg)

    def handle_update_ex():
        if not selected_ex_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione un ejercicio.")
            return
        if not messagebox.askyesno("Confirmar", "Guardar cambios?"): return
        success, msg = modify_exercise(
            connection, selected_ex_id[0],
            e_ex_nombre.get(), combo_grupo.get(),
            e_series.get(), e_reps.get(),
            e_peso.get(), e_descanso.get(),
            e_dia.get(), e_orden.get(), e_notas.get()
        )
        if success:
            messagebox.showinfo("Exito", msg)
            clear_ex_form(); load_exercises()
        else:
            messagebox.showerror("Error", msg)

    def handle_delete_ex():
        if not selected_ex_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione un ejercicio.")
            return
        if not messagebox.askyesno("Confirmar",
                                   "Eliminar este ejercicio?"): return
        success, msg = remove_exercise(connection, selected_ex_id[0])
        if success:
            messagebox.showinfo("Exito", msg)
            clear_ex_form(); load_exercises()
        else:
            messagebox.showerror("Error", msg)

    # ── Layout ──
    frm_top = tk.Frame(parent, bg="#e8e8e8", padx=10, pady=8,
                       relief="groove", bd=1)
    frm_top.pack(fill="x", padx=8, pady=(8, 4))

    tk.Label(frm_top, text="Seleccione un Plan:",
             font=("Arial", 10, "bold"),
             bg="#e8e8e8").grid(row=0, column=0, padx=4, sticky="w")
    combo_plan = ttk.Combobox(frm_top, width=70, state="readonly")
    combo_plan.grid(row=0, column=1, padx=6)
    tk.Button(frm_top, text="Cargar Ejercicios", fg="blue",
              command=load_exercises).grid(row=0, column=2, padx=6)
    tk.Button(frm_top, text="Recargar Planes",
              command=load_plans_combo).grid(row=0, column=3, padx=4)
    lbl_ex_count = tk.Label(frm_top, text="", bg="#e8e8e8",
                             font=("Arial", 9))
    lbl_ex_count.grid(row=1, column=0, columnspan=4, sticky="w", pady=4)

    # PanedWindow para garantizar ancho del formulario
    paned = tk.PanedWindow(parent, orient="horizontal",
                           sashwidth=6, bg="#cccccc")
    paned.pack(fill="both", expand=True, padx=6, pady=4)

    frame_left = tk.Frame(paned, bg="#f0f0f0")
    paned.add(frame_left, minsize=700, stretch="always")

    cols = ("ID","Dia","Orden","Ejercicio","Grupo Muscular",
            "Series","Reps","Peso(kg)","Descanso(s)","Notas")
    tree_ex = ttk.Treeview(frame_left, columns=cols,
                            show="headings", height=20)
    for col, w in zip(cols,
                      [45, 45, 55, 180, 130, 60, 55, 80, 90, 180]):
        tree_ex.heading(col, text=col)
        tree_ex.column(col, width=w, anchor="w")
    sv = ttk.Scrollbar(frame_left, orient="vertical",
                       command=tree_ex.yview)
    tree_ex.configure(yscrollcommand=sv.set)
    tree_ex.pack(side="left", fill="both", expand=True)
    sv.pack(side="left", fill="y")
    tree_ex.bind("<<TreeviewSelect>>", on_ex_select)

    frame_right = tk.Frame(paned, bg="#e8e8e8", padx=16, pady=16)
    paned.add(frame_right, minsize=360, stretch="never")

    tk.Label(frame_right, text="Datos del Ejercicio",
             font=("Arial", 11, "bold"),
             bg="#e8e8e8").grid(row=0, column=0, columnspan=2,
                                pady=(0, 10), sticky="w")

    labels_ex = ["Dia semana * (1-7)", "Orden en el dia *",
                 "Nombre ejercicio *", "Grupo muscular",
                 "Series *", "Repeticiones *",
                 "Peso (kg)", "Descanso (seg)", "Notas"]

    for i, lbl in enumerate(labels_ex, start=1):
        tk.Label(frame_right, text=lbl, anchor="w", width=20,
                 bg="#e8e8e8").grid(row=i, column=0, pady=4, sticky="w")

    e_dia       = tk.Entry(frame_right, width=22)
    e_dia.grid(row=1, column=1, pady=4, sticky="w")
    e_orden     = tk.Entry(frame_right, width=22)
    e_orden.grid(row=2, column=1, pady=4, sticky="w")
    e_ex_nombre = tk.Entry(frame_right, width=22)
    e_ex_nombre.grid(row=3, column=1, pady=4, sticky="w")
    combo_grupo = ttk.Combobox(frame_right, width=20, values=GRUPOS)
    combo_grupo.grid(row=4, column=1, pady=4, sticky="w")
    e_series    = tk.Entry(frame_right, width=22)
    e_series.grid(row=5, column=1, pady=4, sticky="w")
    e_reps      = tk.Entry(frame_right, width=22)
    e_reps.grid(row=6, column=1, pady=4, sticky="w")
    e_peso      = tk.Entry(frame_right, width=22)
    e_peso.grid(row=7, column=1, pady=4, sticky="w")
    e_descanso  = tk.Entry(frame_right, width=22)
    e_descanso.grid(row=8, column=1, pady=4, sticky="w")
    e_notas     = tk.Entry(frame_right, width=22)
    e_notas.grid(row=9, column=1, pady=4, sticky="w")

    tk.Label(frame_right,
             text="1=Lun 2=Mar 3=Mie 4=Jue\n5=Vie 6=Sab 7=Dom",
             font=("Arial", 8), bg="#e8e8e8",
             fg="#666").grid(row=10, column=0, columnspan=2,
                             pady=4, sticky="w")

    btns = tk.Frame(frame_right, bg="#e8e8e8")
    btns.grid(row=11, column=0, columnspan=2, pady=8)

    for txt, cmd, col in [
        ("Agregar Ejercicio",  handle_add,       "green"),
        ("Guardar Cambios",    handle_update_ex, "blue"),
        ("Eliminar Ejercicio", handle_delete_ex, "red"),
        ("Limpiar",            clear_ex_form,    "gray"),
        ("Recargar Planes",    load_plans_combo, "black"),
    ]:
        tk.Button(btns, text=txt, width=26, fg=col, pady=5,
                  command=cmd).pack(pady=3)

    load_plans_combo()


def clear_tree(tree):
    for row in tree.get_children():
        tree.delete(row)