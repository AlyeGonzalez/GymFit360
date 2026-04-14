"""
views/evaluation_view.py
Evaluaciones Fisicas — layout corregido.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

from controllers.evaluation_controller import (
    register_new_physical_evaluation, get_all_evaluations,
    modify_physical_evaluation, remove_physical_evaluation,
    get_client_evaluation_history, calculate_imc, get_imc_category
)
from controllers.client_controller  import get_all_active_clients
from controllers.trainer_controller import get_all_active_trainers


def open_evaluation_management_window(connection):
    window = tk.Toplevel()
    window.title("GymFit360 — Evaluaciones Fisicas")
    window.state("zoomed")          # maximizada
    window.configure(bg="#f0f0f0")

    notebook = ttk.Notebook(window)
    notebook.pack(fill="both", expand=True, padx=8, pady=8)

    tab_all     = tk.Frame(notebook, bg="#f0f0f0")
    tab_history = tk.Frame(notebook, bg="#f0f0f0")
    notebook.add(tab_all,     text="  Todas las Evaluaciones  ")
    notebook.add(tab_history, text="  Historial por Cliente  ")

    build_all_tab(tab_all, connection)
    build_history_tab(tab_history, connection)


# ── PESTANA 1: TODAS ─────────────────────────────────────────
def build_all_tab(parent, connection):
    selected_id = [None]

    def load_all():
        clear_tree(tree)
        for r in get_all_evaluations(connection):
            tree.insert("", "end", values=(
                r["id_evaluacion"],
                f"{r['nombre_cliente']} {r['apellido_cliente']}",
                r["cedula"],
                r["entrenador"] or "—",
                str(r["fecha_evaluacion"])[:10],
                r["peso_kg"]           or "—",
                r["talla_cm"]          or "—",
                r["imc"]               or "—",
                r["porcentaje_grasa"]  or "—",
                r["porcentaje_musculo"] or "—",
            ))
        lbl_count.config(text=f"Total: {len(tree.get_children())}")

    def on_select(event):
        items = tree.selection()
        if not items: return
        vals = tree.item(items[0], "values")
        selected_id[0] = int(vals[0])
        for e, v in zip([e_peso, e_talla, e_grasa, e_musculo],
                        [vals[5], vals[6], vals[8], vals[9]]):
            e.delete(0, tk.END)
            e.insert(0, "" if v == "—" else v)
        update_imc()

    def clear_form():
        selected_id[0] = None
        for e in [e_peso, e_talla, e_grasa, e_musculo,
                  e_presion, e_fc, e_flex, e_observ]:
            e.delete(0, tk.END)
        e_fecha.delete(0, tk.END)
        e_fecha.insert(0, str(date.today()))
        combo_client.set(""); combo_trainer.set("")
        lbl_imc.config(text="IMC: —")
        tree.selection_remove(tree.selection())

    def update_imc(*args):
        imc = calculate_imc(e_peso.get(), e_talla.get())
        if imc:
            lbl_imc.config(
                text=f"IMC: {imc}  →  {get_imc_category(imc)}",
                fg="#1a3a5c")
        else:
            lbl_imc.config(text="IMC: —", fg="#555")

    def populate_combos():
        clients  = get_all_active_clients(connection)
        trainers = get_all_active_trainers(connection)
        combo_client["values"]    = [f"{c['id_cliente']} - {c['apellido']}, {c['nombre']}" for c in clients]
        combo_client.client_ids   = [c["id_cliente"] for c in clients]
        combo_trainer["values"]   = [f"{t['id_entrenador']} - {t['apellido']}, {t['nombre']}" for t in trainers]
        combo_trainer.trainer_ids = [t["id_entrenador"] for t in trainers]

    def get_ids():
        ci = combo_client.current()
        ti = combo_trainer.current()
        return (combo_client.client_ids[ci]   if ci >= 0 else None,
                combo_trainer.trainer_ids[ti]  if ti >= 0 else None)

    def handle_register():
        id_c, id_t = get_ids()
        success, msg = register_new_physical_evaluation(
            connection, id_c, id_t,
            e_fecha.get(), e_peso.get(), e_talla.get(),
            e_grasa.get(), e_musculo.get(),
            e_presion.get(), e_fc.get(),
            e_flex.get(), combo_resist.get(), e_observ.get()
        )
        if success:
            messagebox.showinfo("Exito", msg); clear_form(); load_all()
        else:
            messagebox.showerror("Error", msg)

    def handle_update():
        if not selected_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione una evaluacion."); return
        if not messagebox.askyesno("Confirmar", "Guardar cambios?"): return
        _, id_t = get_ids()
        success, msg = modify_physical_evaluation(
            connection, selected_id[0], id_t,
            e_fecha.get(), e_peso.get(), e_talla.get(),
            e_grasa.get(), e_musculo.get(),
            e_presion.get(), e_fc.get(),
            e_flex.get(), combo_resist.get(), e_observ.get()
        )
        if success:
            messagebox.showinfo("Exito", msg); clear_form(); load_all()
        else:
            messagebox.showerror("Error", msg)

    def handle_delete():
        if not selected_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione una evaluacion."); return
        if not messagebox.askyesno("Confirmar eliminacion",
                                   "Eliminar esta evaluacion?"): return
        success, msg = remove_physical_evaluation(connection, selected_id[0])
        if success:
            messagebox.showinfo("Exito", msg); clear_form(); load_all()
        else:
            messagebox.showerror("Error", msg)

    # ── Layout ──
    frame_left = tk.Frame(parent, bg="#f0f0f0", padx=6, pady=6)
    frame_left.pack(side="left", fill="both", expand=True)

    cols = ("ID","Cliente","Cedula","Entrenador","Fecha",
            "Peso(kg)","Talla(cm)","IMC","% Grasa","% Musculo")
    tree = ttk.Treeview(frame_left, columns=cols, show="headings", height=24)
    for col, w in zip(cols, [50,180,90,160,100,80,80,70,80,90]):
        tree.heading(col, text=col)
        tree.column(col, width=w, anchor="w")
    sv = ttk.Scrollbar(frame_left, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sv.set)
    tree.pack(side="left", fill="both", expand=True)
    sv.pack(side="left", fill="y")
    tree.bind("<<TreeviewSelect>>", on_select)

    lbl_count = tk.Label(frame_left, text="", bg="#f0f0f0", anchor="w")
    lbl_count.pack(fill="x")

    # Panel derecho
    frm_r = tk.Frame(parent, bg="#e8e8e8", padx=14, pady=14,
                     relief="groove", bd=2)
    frm_r.pack(side="right", fill="y", padx=6, pady=6)

    tk.Label(frm_r, text="Datos de la Evaluacion",
             font=("Arial", 11, "bold"), bg="#e8e8e8").pack(pady=(0, 8))

    def fila_combo(etiqueta, valores=[], ancho=24):
        f = tk.Frame(frm_r, bg="#e8e8e8"); f.pack(fill="x", pady=3)
        tk.Label(f, text=etiqueta, width=20, anchor="w",
                 bg="#e8e8e8").pack(side="left")
        cb = ttk.Combobox(f, width=ancho, state="readonly", values=valores)
        cb.pack(side="left")
        return cb

    def fila_entry(etiqueta, ancho=20):
        f = tk.Frame(frm_r, bg="#e8e8e8"); f.pack(fill="x", pady=3)
        tk.Label(f, text=etiqueta, width=20, anchor="w",
                 bg="#e8e8e8").pack(side="left")
        e = tk.Entry(f, width=ancho)
        e.pack(side="left")
        return e

    combo_client  = fila_combo("Cliente *")
    combo_trainer = fila_combo("Entrenador")
    e_fecha       = fila_entry("Fecha * (YYYY-MM-DD)")
    e_fecha.insert(0, str(date.today()))
    e_peso        = fila_entry("Peso (kg)")
    e_peso.bind("<FocusOut>", update_imc)
    e_talla       = fila_entry("Talla (cm)")
    e_talla.bind("<FocusOut>", update_imc)

    lbl_imc = tk.Label(frm_r, text="IMC: —", font=("Arial", 9, "bold"),
                       bg="#e8e8e8", fg="#555")
    lbl_imc.pack(anchor="w", padx=4, pady=2)

    e_grasa   = fila_entry("% Grasa corporal")
    e_musculo = fila_entry("% Masa muscular")
    e_presion = fila_entry("Presion arterial")
    e_fc      = fila_entry("FC reposo (rpm)")
    e_flex    = fila_entry("Flexibilidad (cm)")

    combo_resist = fila_combo("Resistencia",
                              ["baja", "media", "alta", "excelente"])
    e_observ = fila_entry("Observaciones")

    tk.Frame(frm_r, bg="#e8e8e8", height=8).pack()
    for txt, cmd, col in [
        ("Registrar Evaluacion", handle_register, "green"),
        ("Guardar Cambios",      handle_update,   "blue"),
        ("Eliminar Evaluacion",  handle_delete,   "red"),
        ("Limpiar",              clear_form,      "gray"),
        ("Recargar Combos",      populate_combos, "black"),
    ]:
        tk.Button(frm_r, text=txt, width=26, fg=col, pady=5,
                  command=cmd).pack(pady=3)

    populate_combos()
    load_all()


# ── PESTANA 2: HISTORIAL POR CLIENTE ─────────────────────────
def build_history_tab(parent, connection):

    def populate_combo():
        clients = get_all_active_clients(connection)
        combo_client["values"]  = [
            f"{c['id_cliente']} - {c['apellido']}, {c['nombre']}"
            for c in clients
        ]
        combo_client.client_ids = [c["id_cliente"] for c in clients]

    def load_history():
        idx = combo_client.current()
        if idx < 0:
            messagebox.showwarning("Advertencia", "Seleccione un cliente."); return
        clear_tree(tree_h)
        records = get_client_evaluation_history(
            connection, combo_client.client_ids[idx])
        for r in records:
            tree_h.insert("", "end", values=(
                r["id_evaluacion"],
                r["entrenador"]                or "—",
                str(r["fecha_evaluacion"])[:10],
                r["peso_kg"]                   or "—",
                r["talla_cm"]                  or "—",
                r["imc"]                       or "—",
                r["porcentaje_grasa"]          or "—",
                r["porcentaje_musculo"]        or "—",
                r["presion_arterial"]          or "—",
                r["frecuencia_cardiaca_reposo"] or "—",
                r["flexibilidad_cm"]           or "—",
                r["resistencia_nivel"]         or "—",
            ))
        lbl_hist.config(text=f"Evaluaciones encontradas: {len(tree_h.get_children())}")

    frm_top = tk.Frame(parent, bg="#e8e8e8", padx=10, pady=8,
                       relief="groove", bd=1)
    frm_top.pack(fill="x", padx=8, pady=(8, 4))

    tk.Label(frm_top, text="Historial de Evaluaciones por Cliente",
             font=("Arial", 11, "bold"), bg="#e8e8e8").grid(
        row=0, column=0, columnspan=4, pady=(0, 8), sticky="w")

    tk.Label(frm_top, text="Cliente:", bg="#e8e8e8").grid(
        row=1, column=0, padx=4, sticky="e")
    combo_client = ttk.Combobox(frm_top, width=40, state="readonly")
    combo_client.grid(row=1, column=1, padx=4)

    tk.Button(frm_top, text="Ver Historial", fg="blue",
              command=load_history).grid(row=1, column=2, padx=8)
    tk.Button(frm_top, text="Recargar Clientes",
              command=populate_combo).grid(row=1, column=3, padx=4)

    lbl_hist = tk.Label(frm_top, text="", bg="#e8e8e8", font=("Arial", 9))
    lbl_hist.grid(row=2, column=0, columnspan=4, sticky="w", pady=4)

    frm_tree = tk.Frame(parent, bg="#f0f0f0", padx=8)
    frm_tree.pack(fill="both", expand=True, padx=8, pady=4)

    cols = ("ID","Entrenador","Fecha","Peso","Talla","IMC",
            "% Grasa","% Musculo","Presion","FC","Flex","Resist.")
    tree_h = ttk.Treeview(frm_tree, columns=cols, show="headings", height=22)
    for col, w in zip(cols, [50,160,100,70,70,65,75,85,90,80,75,80]):
        tree_h.heading(col, text=col)
        tree_h.column(col, width=w, anchor="w")
    sv = ttk.Scrollbar(frm_tree, orient="vertical", command=tree_h.yview)
    tree_h.configure(yscrollcommand=sv.set)
    tree_h.pack(side="left", fill="both", expand=True)
    sv.pack(side="left", fill="y")

    populate_combo()


def clear_tree(tree):
    for row in tree.get_children():
        tree.delete(row)