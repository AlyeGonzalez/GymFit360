"""
views/membership_view.py
Interfaz gráfica para Planes de Membresía y asignación a Clientes.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from controllers.membership_controller import (
    register_new_membership_plan, get_all_active_membership_plans,
    modify_membership_plan, remove_membership_plan,
    assign_membership_to_client, get_all_memberships_with_details,
    cancel_client_membership
)
from controllers.client_controller import get_all_active_clients


def open_membership_management_window(connection):
    """Abre la ventana de gestión de membresías con dos pestañas."""
    window = tk.Toplevel()
    window.title("GymFit360 — Membresías")
    window.geometry("1000x600")
    window.configure(bg="#f0f0f0")

    notebook = ttk.Notebook(window)
    notebook.pack(fill="both", expand=True, padx=8, pady=8)

    tab_plans = tk.Frame(notebook, bg="#f0f0f0")
    tab_memberships = tk.Frame(notebook, bg="#f0f0f0")
    notebook.add(tab_plans, text="  Planes de Membresía  ")
    notebook.add(tab_memberships, text="  Membresías de Clientes  ")

    build_plans_tab(tab_plans, connection)
    build_memberships_tab(tab_memberships, connection)


# ============================================================
# PESTAÑA 1: PLANES DE MEMBRESÍA
# ============================================================

def build_plans_tab(parent, connection):
    """Construye la pestaña de gestión de planes."""
    selected_plan_id = [None]

    def load_all_plans():
        clear_treeview_rows(treeview_plans)
        plans = get_all_active_membership_plans(connection)
        for plan in plans:
            treeview_plans.insert("", "end", values=(
                plan["id_plan"],
                plan["nombre_plan"],
                plan["descripcion"] or "",
                plan["duracion_dias"],
                f"{float(plan['precio']):.2f}"
            ))
        label_count.config(text=f"Total planes: {len(plans)}")

    def on_plan_selected(event):
        items = treeview_plans.selection()
        if not items:
            return
        vals = treeview_plans.item(items[0], "values")
        selected_plan_id[0] = int(vals[0])
        entry_nombre_plan.delete(0, tk.END); entry_nombre_plan.insert(0, vals[1])
        entry_descripcion.delete(0, tk.END); entry_descripcion.insert(0, vals[2])
        entry_duracion.delete(0, tk.END); entry_duracion.insert(0, vals[3])
        entry_precio.delete(0, tk.END); entry_precio.insert(0, vals[4])

    def clear_plan_form():
        selected_plan_id[0] = None
        for e in [entry_nombre_plan, entry_descripcion, entry_duracion, entry_precio]:
            e.delete(0, tk.END)
        treeview_plans.selection_remove(treeview_plans.selection())

    def handle_register_plan():
        success, message = register_new_membership_plan(
            connection, entry_nombre_plan.get(), entry_descripcion.get(),
            entry_duracion.get(), entry_precio.get()
        )
        if success:
            messagebox.showinfo("Éxito", message); clear_plan_form(); load_all_plans()
        else:
            messagebox.showerror("Error", message)

    def handle_update_plan():
        if not selected_plan_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione un plan para modificar."); return
        if not messagebox.askyesno("Confirmar", "¿Guardar cambios en el plan?"): return
        success, message = modify_membership_plan(
            connection, selected_plan_id[0], entry_nombre_plan.get(),
            entry_descripcion.get(), entry_duracion.get(), entry_precio.get()
        )
        if success:
            messagebox.showinfo("Éxito", message); clear_plan_form(); load_all_plans()
        else:
            messagebox.showerror("Error", message)

    def handle_delete_plan():
        if not selected_plan_id[0]:
            messagebox.showwarning("Advertencia", "Seleccione un plan para eliminar."); return
        if not messagebox.askyesno("Confirmar eliminación",
                                   "¿Eliminar este plan de membresía?"): return
        success, message = remove_membership_plan(connection, selected_plan_id[0])
        if success:
            messagebox.showinfo("Éxito", message); clear_plan_form(); load_all_plans()
        else:
            messagebox.showerror("Error", message)

    # Layout
    frame_left = tk.Frame(parent, bg="#f0f0f0", padx=6, pady=6)
    frame_left.pack(side="left", fill="both", expand=True)

    columns = ("ID", "Nombre del Plan", "Descripción", "Días", "Precio ($)")
    treeview_plans = ttk.Treeview(frame_left, columns=columns, show="headings", height=22)
    for col, w in zip(columns, [40, 180, 260, 60, 90]):
        treeview_plans.heading(col, text=col)
        treeview_plans.column(col, width=w, anchor="w")
    sv = ttk.Scrollbar(frame_left, orient="vertical", command=treeview_plans.yview)
    treeview_plans.configure(yscrollcommand=sv.set)
    treeview_plans.pack(side="left", fill="both", expand=True)
    sv.pack(side="left", fill="y")
    treeview_plans.bind("<<TreeviewSelect>>", on_plan_selected)

    label_count = tk.Label(frame_left, text="", bg="#f0f0f0", anchor="w")
    label_count.pack(fill="x")

    frame_right = tk.Frame(parent, bg="#e8e8e8", padx=14, pady=14,
                           relief="groove", bd=2)
    frame_right.pack(side="right", fill="y", padx=8, pady=8)

    tk.Label(frame_right, text="Datos del Plan",
             font=("Arial", 11, "bold"), bg="#e8e8e8").pack(pady=(0, 10))

    def make_row(label_text):
        row = tk.Frame(frame_right, bg="#e8e8e8")
        row.pack(fill="x", pady=3)
        tk.Label(row, text=label_text, width=18, anchor="w", bg="#e8e8e8").pack(side="left")
        e = tk.Entry(row, width=22)
        e.pack(side="left")
        return e

    entry_nombre_plan = make_row("Nombre del Plan *")
    entry_descripcion = make_row("Descripción")
    entry_duracion    = make_row("Duración (días) *")
    entry_precio      = make_row("Precio ($) *")

    tk.Frame(frame_right, bg="#e8e8e8", height=10).pack()
    for txt, cmd, col in [
        ("Registrar Plan",  handle_register_plan,  "green"),
        ("Guardar Cambios", handle_update_plan,     "blue"),
        ("Eliminar Plan",   handle_delete_plan,     "red"),
        ("Limpiar",         clear_plan_form,        "gray"),
    ]:
        tk.Button(frame_right, text=txt, width=22, fg=col,
                  pady=4, command=cmd).pack(pady=3)

    load_all_plans()


# ============================================================
# PESTAÑA 2: MEMBRESÍAS DE CLIENTES
# ============================================================

def build_memberships_tab(parent, connection):
    """Construye la pestaña de asignación de membresías a clientes."""
    selected_membership_id = [None]

    def load_all_memberships():
        clear_treeview_rows(treeview_memberships)
        memberships = get_all_memberships_with_details(connection)
        for m in memberships:
            treeview_memberships.insert("", "end", values=(
                m["id_membresia"],
                m["nombre"] + " " + m["apellido"],
                m["cedula"],
                m["nombre_plan"],
                str(m["fecha_inicio"]),
                str(m["fecha_fin"]),
                m["estado"].upper()
            ))
        label_count.config(text=f"Total membresías: {len(memberships)}")

    def populate_client_combobox():
        clients = get_all_active_clients(connection)
        combo_client_values = [f"{c['id_cliente']} - {c['apellido']}, {c['nombre']}"
                               for c in clients]
        combo_client["values"] = combo_client_values
        combo_client.client_ids = [c["id_cliente"] for c in clients]

    def populate_plan_combobox():
        plans = get_all_active_membership_plans(connection)
        combo_plan["values"] = [f"{p['id_plan']} - {p['nombre_plan']} ({p['duracion_dias']} días)"
                                for p in plans]
        combo_plan.plan_ids = [p["id_plan"] for p in plans]

    def on_membership_selected(event):
        items = treeview_memberships.selection()
        if not items:
            return
        vals = treeview_memberships.item(items[0], "values")
        selected_membership_id[0] = int(vals[0])

    def handle_assign_membership():
        client_idx = combo_client.current()
        plan_idx   = combo_plan.current()
        if client_idx < 0:
            messagebox.showwarning("Advertencia", "Seleccione un cliente."); return
        if plan_idx < 0:
            messagebox.showwarning("Advertencia", "Seleccione un plan."); return
        id_cliente = combo_client.client_ids[client_idx]
        id_plan    = combo_plan.plan_ids[plan_idx]
        fecha_inicio = entry_fecha_inicio.get().strip()
        if not fecha_inicio:
            fecha_inicio = str(date.today())

        success, message = assign_membership_to_client(
            connection, id_cliente, id_plan, fecha_inicio
        )
        if success:
            messagebox.showinfo("Éxito", message)
            combo_client.set("")
            combo_plan.set("")
            entry_fecha_inicio.delete(0, tk.END)
            load_all_memberships()
        else:
            messagebox.showerror("Error", message)

    def handle_cancel_membership():
        if not selected_membership_id[0]:
            messagebox.showwarning("Advertencia",
                                   "Seleccione una membresía para cancelar."); return
        if not messagebox.askyesno("Confirmar",
                                   "¿Cancelar la membresía seleccionada?"): return
        success, message = cancel_client_membership(connection, selected_membership_id[0])
        if success:
            messagebox.showinfo("Éxito", message)
            selected_membership_id[0] = None
            load_all_memberships()
        else:
            messagebox.showerror("Error", message)

    # Layout
    frame_left = tk.Frame(parent, bg="#f0f0f0", padx=6, pady=6)
    frame_left.pack(side="left", fill="both", expand=True)

    columns = ("ID", "Cliente", "Cédula", "Plan", "Inicio", "Fin", "Estado")
    treeview_memberships = ttk.Treeview(frame_left, columns=columns,
                                        show="headings", height=22)
    for col, w in zip(columns, [40, 180, 90, 160, 90, 90, 80]):
        treeview_memberships.heading(col, text=col)
        treeview_memberships.column(col, width=w, anchor="w")
    sv = ttk.Scrollbar(frame_left, orient="vertical", command=treeview_memberships.yview)
    treeview_memberships.configure(yscrollcommand=sv.set)
    treeview_memberships.pack(side="left", fill="both", expand=True)
    sv.pack(side="left", fill="y")
    treeview_memberships.bind("<<TreeviewSelect>>", on_membership_selected)

    label_count = tk.Label(frame_left, text="", bg="#f0f0f0", anchor="w")
    label_count.pack(fill="x")

    frame_right = tk.Frame(parent, bg="#e8e8e8", padx=14, pady=14,
                           relief="groove", bd=2)
    frame_right.pack(side="right", fill="y", padx=8, pady=8)

    tk.Label(frame_right, text="Asignar Membresía",
             font=("Arial", 11, "bold"), bg="#e8e8e8").pack(pady=(0, 10))

    def make_combo_row(label_text):
        row = tk.Frame(frame_right, bg="#e8e8e8")
        row.pack(fill="x", pady=4)
        tk.Label(row, text=label_text, width=18, anchor="w", bg="#e8e8e8").pack(side="left")
        combo = ttk.Combobox(row, width=28, state="readonly")
        combo.pack(side="left")
        return combo

    combo_client = make_combo_row("Cliente *")
    combo_plan   = make_combo_row("Plan *")

    row_fecha = tk.Frame(frame_right, bg="#e8e8e8")
    row_fecha.pack(fill="x", pady=4)
    tk.Label(row_fecha, text="Fecha Inicio *", width=18, anchor="w",
             bg="#e8e8e8").pack(side="left")
    entry_fecha_inicio = tk.Entry(row_fecha, width=20)
    entry_fecha_inicio.insert(0, str(date.today()))
    entry_fecha_inicio.pack(side="left")

    tk.Label(frame_right, text="(Si no indica fecha, se usa hoy)",
             font=("Arial", 8), bg="#e8e8e8", fg="#666").pack()

    tk.Frame(frame_right, bg="#e8e8e8", height=10).pack()
    tk.Button(frame_right, text="Asignar Membresía", width=24,
              fg="green", pady=4,
              command=handle_assign_membership).pack(pady=3)
    tk.Button(frame_right, text="Cancelar Membresía Seleccionada",
              width=24, fg="red", pady=4,
              command=handle_cancel_membership).pack(pady=3)
    tk.Button(frame_right, text="Actualizar Lista", width=24,
              command=load_all_memberships).pack(pady=3)
    tk.Button(frame_right, text="Recargar Combos", width=24,
              command=lambda: [populate_client_combobox(),
                               populate_plan_combobox()]).pack(pady=3)

    populate_client_combobox()
    populate_plan_combobox()
    load_all_memberships()


def clear_treeview_rows(treeview_widget):
    for row in treeview_widget.get_children():
        treeview_widget.delete(row)
