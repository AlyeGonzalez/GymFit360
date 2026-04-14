"""
views/report_view.py
Interfaz gráfica para la generación de Reportes en GymFit360.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from controllers.attendance_controller import generate_attendance_report_by_date_range
from controllers.payment_controller import generate_revenue_report_by_plan_and_date_range


def open_reports_window(connection):
    """Abre la ventana de reportes con dos pestañas."""
    window = tk.Toplevel()
    window.title("GymFit360 — Reportes")
    window.geometry("860x560")
    window.configure(bg="#f0f0f0")

    notebook = ttk.Notebook(window)
    notebook.pack(fill="both", expand=True, padx=8, pady=8)

    tab_attendance = tk.Frame(notebook, bg="#f0f0f0")
    tab_revenue    = tk.Frame(notebook, bg="#f0f0f0")
    notebook.add(tab_attendance, text="  Asistencias por Cliente  ")
    notebook.add(tab_revenue,    text="  Ingresos por Plan  ")

    build_attendance_report_tab(tab_attendance, connection)
    build_revenue_report_tab(tab_revenue, connection)


# ============================================================
# REPORTE 1: ASISTENCIAS POR CLIENTE EN RANGO DE FECHAS
# ============================================================

def build_attendance_report_tab(parent, connection):
    """Construye la pestaña de reporte de asistencias."""

    # Filtros
    frame_filters = tk.Frame(parent, bg="#e8e8e8", padx=10, pady=8,
                             relief="groove", bd=1)
    frame_filters.pack(fill="x", padx=8, pady=(8, 4))

    tk.Label(frame_filters, text="Reporte de Asistencias por Cliente",
             font=("Arial", 11, "bold"), bg="#e8e8e8").grid(
        row=0, column=0, columnspan=6, pady=(0, 8), sticky="w")

    tk.Label(frame_filters, text="Fecha Inicio:", bg="#e8e8e8").grid(
        row=1, column=0, padx=4, sticky="e")
    entry_fecha_inicio = tk.Entry(frame_filters, width=14)
    first_day_of_month = date.today().replace(day=1)
    entry_fecha_inicio.insert(0, str(first_day_of_month))
    entry_fecha_inicio.grid(row=1, column=1, padx=4)

    tk.Label(frame_filters, text="Fecha Fin:", bg="#e8e8e8").grid(
        row=1, column=2, padx=4, sticky="e")
    entry_fecha_fin = tk.Entry(frame_filters, width=14)
    entry_fecha_fin.insert(0, str(date.today()))
    entry_fecha_fin.grid(row=1, column=3, padx=4)

    label_result_info = tk.Label(frame_filters, text="", bg="#e8e8e8",
                                 fg="#333", font=("Arial", 9))
    label_result_info.grid(row=1, column=5, padx=10)

    # Treeview
    frame_tree = tk.Frame(parent, bg="#f0f0f0", padx=8)
    frame_tree.pack(fill="both", expand=True, padx=8, pady=4)

    columns_att = ("ID Cliente", "Nombre", "Apellido", "Cédula", "Total Asistencias")
    treeview_attendance_report = ttk.Treeview(frame_tree, columns=columns_att,
                                              show="headings", height=18)
    for col, w in zip(columns_att, [80, 180, 180, 110, 130]):
        treeview_attendance_report.heading(col, text=col)
        treeview_attendance_report.column(col, width=w, anchor="w")
    sv = ttk.Scrollbar(frame_tree, orient="vertical",
                       command=treeview_attendance_report.yview)
    treeview_attendance_report.configure(yscrollcommand=sv.set)
    treeview_attendance_report.pack(side="left", fill="both", expand=True)
    sv.pack(side="left", fill="y")

    def generate_attendance_report():
        fecha_inicio = entry_fecha_inicio.get().strip()
        fecha_fin    = entry_fecha_fin.get().strip()

        success, result = generate_attendance_report_by_date_range(
            connection, fecha_inicio, fecha_fin
        )
        if not success:
            messagebox.showerror("Error", result); return

        clear_treeview_rows(treeview_attendance_report)
        total_asistencias = 0
        for record in result:
            treeview_attendance_report.insert("", "end", values=(
                record["id_cliente"],
                record["nombre"],
                record["apellido"],
                record["cedula"],
                record["total_asistencias"]
            ))
            total_asistencias += record["total_asistencias"]

        label_result_info.config(
            text=f"Clientes con asistencia: {len(result)} | "
                 f"Total asistencias: {total_asistencias}"
        )

    tk.Button(frame_filters, text="Generar Reporte", width=18,
              fg="blue", pady=3,
              command=generate_attendance_report).grid(row=1, column=4, padx=8)


# ============================================================
# REPORTE 2: INGRESOS POR TIPO DE PLAN EN UN PERÍODO
# ============================================================

def build_revenue_report_tab(parent, connection):
    """Construye la pestaña de reporte de ingresos."""

    frame_filters = tk.Frame(parent, bg="#e8e8e8", padx=10, pady=8,
                             relief="groove", bd=1)
    frame_filters.pack(fill="x", padx=8, pady=(8, 4))

    tk.Label(frame_filters, text="Reporte de Ingresos por Plan de Membresía",
             font=("Arial", 11, "bold"), bg="#e8e8e8").grid(
        row=0, column=0, columnspan=6, pady=(0, 8), sticky="w")

    tk.Label(frame_filters, text="Fecha Inicio:", bg="#e8e8e8").grid(
        row=1, column=0, padx=4, sticky="e")
    entry_fecha_inicio = tk.Entry(frame_filters, width=14)
    first_day_of_month = date.today().replace(day=1)
    entry_fecha_inicio.insert(0, str(first_day_of_month))
    entry_fecha_inicio.grid(row=1, column=1, padx=4)

    tk.Label(frame_filters, text="Fecha Fin:", bg="#e8e8e8").grid(
        row=1, column=2, padx=4, sticky="e")
    entry_fecha_fin = tk.Entry(frame_filters, width=14)
    entry_fecha_fin.insert(0, str(date.today()))
    entry_fecha_fin.grid(row=1, column=3, padx=4)

    label_total = tk.Label(frame_filters, text="", bg="#e8e8e8",
                           fg="#333", font=("Arial", 9, "bold"))
    label_total.grid(row=1, column=5, padx=10)

    frame_tree = tk.Frame(parent, bg="#f0f0f0", padx=8)
    frame_tree.pack(fill="both", expand=True, padx=8, pady=4)

    columns_rev = ("Plan de Membresía", "Cantidad de Pagos", "Total Ingresos ($)")
    treeview_revenue_report = ttk.Treeview(frame_tree, columns=columns_rev,
                                           show="headings", height=18)
    for col, w in zip(columns_rev, [300, 160, 200]):
        treeview_revenue_report.heading(col, text=col)
        treeview_revenue_report.column(col, width=w, anchor="w")
    sv = ttk.Scrollbar(frame_tree, orient="vertical",
                       command=treeview_revenue_report.yview)
    treeview_revenue_report.configure(yscrollcommand=sv.set)
    treeview_revenue_report.pack(side="left", fill="both", expand=True)
    sv.pack(side="left", fill="y")

    def generate_revenue_report():
        fecha_inicio = entry_fecha_inicio.get().strip()
        fecha_fin    = entry_fecha_fin.get().strip()

        success, result = generate_revenue_report_by_plan_and_date_range(
            connection, fecha_inicio, fecha_fin
        )
        if not success:
            messagebox.showerror("Error", result); return

        clear_treeview_rows(treeview_revenue_report)
        grand_total = 0.0
        for record in result:
            total_plan = float(record["total_ingresos"])
            grand_total += total_plan
            treeview_revenue_report.insert("", "end", values=(
                record["nombre_plan"],
                record["cantidad_pagos"],
                f"{total_plan:.2f}"
            ))

        if result:
            # Fila de totales
            treeview_revenue_report.insert("", "end", values=(
                "─── TOTAL ───",
                sum(int(r["cantidad_pagos"]) for r in result),
                f"{grand_total:.2f}"
            ))

        label_total.config(
            text=f"Ingresos totales: ${grand_total:.2f} | Planes: {len(result)}"
        )

    tk.Button(frame_filters, text="Generar Reporte", width=18,
              fg="blue", pady=3,
              command=generate_revenue_report).grid(row=1, column=4, padx=8)


def clear_treeview_rows(treeview_widget):
    for row in treeview_widget.get_children():
        treeview_widget.delete(row)
