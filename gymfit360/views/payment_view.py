"""
views/payment_view.py
Interfaz gráfica para el registro de Pagos en GymFit360.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from controllers.payment_controller import (
    register_new_payment, get_all_payments_with_details,
    remove_payment_record
)
from controllers.client_controller import get_all_active_clients
from controllers.membership_controller import get_client_active_membership


def open_payment_management_window(connection):
    """Abre la ventana de gestión de pagos."""
    window = tk.Toplevel()
    window.title("GymFit360 — Registro de Pagos")
    window.geometry("1040x600")
    window.configure(bg="#f0f0f0")

    selected_payment_id  = [None]
    current_membership_id = [None]

    def load_and_display_all_payments():
        clear_treeview_rows(treeview_payments)
        payments = get_all_payments_with_details(connection)
        for pmt in payments:
            treeview_payments.insert("", "end", values=(
                pmt["id_pago"],
                pmt["nombre_cliente"] + " " + pmt["apellido_cliente"],
                pmt["cedula"],
                pmt["nombre_plan"] or "Sin plan",
                f"{float(pmt['monto']):.2f}",
                str(pmt["fecha_pago"]),
                pmt["metodo_pago"],
                pmt["observacion"] or ""
            ))
        label_count.config(text=f"Total pagos mostrados: {len(payments)}")

    def populate_client_combobox():
        clients = get_all_active_clients(connection)
        combo_client["values"] = [
            f"{c['id_cliente']} - {c['apellido']}, {c['nombre']}"
            for c in clients
        ]
        combo_client.client_ids = [c["id_cliente"] for c in clients]

    def on_client_selected(event):
        """Al seleccionar cliente, busca su membresía activa."""
        idx = combo_client.current()
        if idx < 0:
            return
        id_cliente = combo_client.client_ids[idx]
        membership = get_client_active_membership(connection, id_cliente)
        if membership:
            current_membership_id[0] = membership["id_membresia"]
            label_membership_info.config(
                text=f"Membresía activa: {membership['nombre_plan']} "
                     f"(vence: {str(membership['fecha_fin'])})",
                fg="green"
            )
        else:
            current_membership_id[0] = None
            label_membership_info.config(
                text="Sin membresía activa.", fg="orange"
            )

    def on_payment_selected(event):
        items = treeview_payments.selection()
        if not items:
            return
        vals = treeview_payments.item(items[0], "values")
        selected_payment_id[0] = int(vals[0])

    def handle_register_payment():
        client_idx = combo_client.current()
        if client_idx < 0:
            messagebox.showwarning("Advertencia", "Seleccione un cliente."); return

        id_cliente    = combo_client.client_ids[client_idx]
        id_membresia  = current_membership_id[0]
        monto         = entry_monto.get().strip()
        fecha_pago    = entry_fecha_pago.get().strip()
        metodo_pago   = combo_metodo.get()
        observacion   = entry_observacion.get().strip()

        success, message = register_new_payment(
            connection, id_cliente, id_membresia,
            monto, fecha_pago, metodo_pago, observacion
        )
        if success:
            messagebox.showinfo("Éxito", message)
            entry_monto.delete(0, tk.END)
            entry_observacion.delete(0, tk.END)
            combo_client.set("")
            label_membership_info.config(text="", fg="black")
            current_membership_id[0] = None
            load_and_display_all_payments()
        else:
            messagebox.showerror("Error", message)

    def handle_delete_payment():
        if not selected_payment_id[0]:
            messagebox.showwarning("Advertencia",
                                   "Seleccione un pago para eliminar."); return
        if not messagebox.askyesno("Confirmar eliminación",
                                   "¿Eliminar este registro de pago?\n"
                                   "Esta acción no se puede deshacer."):
            return
        success, message = remove_payment_record(connection, selected_payment_id[0])
        if success:
            messagebox.showinfo("Éxito", message)
            selected_payment_id[0] = None
            load_and_display_all_payments()
        else:
            messagebox.showerror("Error", message)

    # ---- Layout ----
    frame_left = tk.Frame(window, bg="#f0f0f0", padx=6, pady=6)
    frame_left.pack(side="left", fill="both", expand=True)

    tk.Label(frame_left, text="Historial de Pagos (últimos 500)",
             font=("Arial", 10, "bold"), bg="#f0f0f0").pack(anchor="w", pady=(0, 4))

    columns = ("ID", "Cliente", "Cédula", "Plan", "Monto ($)",
                "Fecha Pago", "Método", "Observación")
    treeview_payments = ttk.Treeview(frame_left, columns=columns,
                                     show="headings", height=24)
    for col, w in zip(columns, [40, 170, 80, 130, 80, 90, 90, 160]):
        treeview_payments.heading(col, text=col)
        treeview_payments.column(col, width=w, anchor="w")
    sv = ttk.Scrollbar(frame_left, orient="vertical", command=treeview_payments.yview)
    treeview_payments.configure(yscrollcommand=sv.set)
    treeview_payments.pack(side="left", fill="both", expand=True)
    sv.pack(side="left", fill="y")
    treeview_payments.bind("<<TreeviewSelect>>", on_payment_selected)

    label_count = tk.Label(frame_left, text="", bg="#f0f0f0", anchor="w")
    label_count.pack(fill="x")

    frame_right = tk.Frame(window, bg="#e8e8e8", padx=14, pady=14,
                           relief="groove", bd=2)
    frame_right.pack(side="right", fill="y", padx=8, pady=8)

    tk.Label(frame_right, text="Registrar Pago",
             font=("Arial", 11, "bold"), bg="#e8e8e8").pack(pady=(0, 10))

    # Cliente
    row_client = tk.Frame(frame_right, bg="#e8e8e8")
    row_client.pack(fill="x", pady=4)
    tk.Label(row_client, text="Cliente *", width=16, anchor="w",
             bg="#e8e8e8").pack(side="left")
    combo_client = ttk.Combobox(row_client, width=28, state="readonly")
    combo_client.pack(side="left")
    combo_client.bind("<<ComboboxSelected>>", on_client_selected)

    label_membership_info = tk.Label(frame_right, text="",
                                     font=("Arial", 8), bg="#e8e8e8",
                                     wraplength=240, justify="left")
    label_membership_info.pack(anchor="w", padx=4, pady=2)

    def make_entry_row(label_text, default_val=""):
        row = tk.Frame(frame_right, bg="#e8e8e8")
        row.pack(fill="x", pady=4)
        tk.Label(row, text=label_text, width=16, anchor="w",
                 bg="#e8e8e8").pack(side="left")
        e = tk.Entry(row, width=22)
        if default_val:
            e.insert(0, default_val)
        e.pack(side="left")
        return e

    entry_monto      = make_entry_row("Monto ($) *")
    entry_fecha_pago = make_entry_row("Fecha Pago *", str(date.today()))

    row_metodo = tk.Frame(frame_right, bg="#e8e8e8")
    row_metodo.pack(fill="x", pady=4)
    tk.Label(row_metodo, text="Método Pago *", width=16, anchor="w",
             bg="#e8e8e8").pack(side="left")
    combo_metodo = ttk.Combobox(row_metodo, width=20, state="readonly",
                                 values=["efectivo", "tarjeta", "transferencia"])
    combo_metodo.current(0)
    combo_metodo.pack(side="left")

    entry_observacion = make_entry_row("Observación")

    tk.Frame(frame_right, bg="#e8e8e8", height=10).pack()
    tk.Button(frame_right, text="Registrar Pago", width=24,
              fg="green", pady=5,
              command=handle_register_payment).pack(pady=4)
    tk.Button(frame_right, text="Eliminar Pago Seleccionado",
              width=24, fg="red", pady=5,
              command=handle_delete_payment).pack(pady=4)
    tk.Button(frame_right, text="Actualizar Lista", width=24,
              command=load_and_display_all_payments).pack(pady=4)
    tk.Button(frame_right, text="Recargar Clientes", width=24,
              command=populate_client_combobox).pack(pady=4)

    populate_client_combobox()
    load_and_display_all_payments()


def clear_treeview_rows(treeview_widget):
    for row in treeview_widget.get_children():
        treeview_widget.delete(row)
