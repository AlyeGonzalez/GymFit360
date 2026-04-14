import tkinter as tk
from tkinter import messagebox


def open_main_menu_window(root, conn, username):
    """Abre el menu principal sobre la raiz existente."""

    win = tk.Toplevel(root)
    win.title("GymFit360 — Menu Principal")
    win.geometry("1100x650")
    win.resizable(False, False)
    win.configure(bg="#f0f0f0")
    win.lift()
    win.focus_force()
    win.attributes('-topmost', True)
    win.after(200, lambda: win.attributes('-topmost', False))

    def salir():
        if messagebox.askokcancel("Salir", "Desea cerrar la aplicacion?"):
            try: conn.close()
            except: pass
            root.destroy()

    win.protocol("WM_DELETE_WINDOW", salir)

    # ── Encabezado ──
    frm_h = tk.Frame(win, bg="#1a1a2e", pady=14)
    frm_h.pack(fill="x")
    tk.Label(frm_h, text="GymFit360",
             font=("Arial", 22, "bold"),
             bg="#1a1a2e", fg="white").pack()
    tk.Label(frm_h,
             text="Sistema de Gestion de Centro de Acondicionamiento Fisico",
             font=("Arial", 9), bg="#1a1a2e", fg="#aaa").pack()

    frm_u = tk.Frame(win, bg="#e0e0e0", pady=5)
    frm_u.pack(fill="x")
    tk.Label(frm_u, text=f"  Usuario activo: {username}",
             font=("Arial", 9), bg="#e0e0e0", fg="#333").pack(side="left")

    # ── Botones ──
    frm_b = tk.Frame(win, bg="#f0f0f0", padx=60, pady=16)
    frm_b.pack(expand=True, fill="both")

    tk.Label(frm_b, text="Modulos del Sistema",
             font=("Arial", 12, "bold"), bg="#f0f0f0").pack(pady=(0, 12))

    def abrir(modulo):
        try:
            if modulo == "clientes":
                from views.client_view import open_client_management_window
                open_client_management_window(conn)
            elif modulo == "entrenadores":
                from views.trainer_view import open_trainer_management_window
                open_trainer_management_window(conn)
            elif modulo == "membresias":
                from views.membership_view import open_membership_management_window
                open_membership_management_window(conn)
            elif modulo == "clases":
                from views.class_view import open_class_management_window
                open_class_management_window(conn)
            elif modulo == "asistencias":
                from views.attendance_view import open_attendance_management_window
                open_attendance_management_window(conn)
            elif modulo == "pagos":
                from views.payment_view import open_payment_management_window
                open_payment_management_window(conn)
            elif modulo == "evaluaciones":
                from views.evaluation_view import open_evaluation_management_window
                open_evaluation_management_window(conn)
            elif modulo == "planes_entrenamiento":
                from views.training_plan_view import open_training_plan_management_window
                open_training_plan_management_window(conn)
            elif modulo == "reportes":
                from views.report_view import open_reports_window
                open_reports_window(conn)
        except Exception as e:
            messagebox.showerror("Error",
                f"No se pudo abrir el modulo:\n{e}")

    # Modulos originales en azul, nuevos en verde
    modulos = [
        ("Gestion de Clientes",                    "clientes",            "#1a1a2e"),
        ("Gestion de Entrenadores",                "entrenadores",        "#1a1a2e"),
        ("Planes de Membresia",                    "membresias",          "#1a1a2e"),
        ("Clases Grupales",                        "clases",              "#1a1a2e"),
        ("Registro de Asistencias",                "asistencias",         "#1a1a2e"),
        ("Registro de Pagos",                      "pagos",               "#1a1a2e"),
        ("Evaluaciones Fisicas",                   "evaluaciones",        "#1a1a2e"),
        ("Planes de Entrenamiento Personalizados", "planes_entrenamiento", "#1a1a2e"),
        ("Reportes",                               "reportes",            "#1a1a2e"),
    ]

    for texto, modulo, color in modulos:
        tk.Button(
            frm_b, text=texto, width=36, pady=6,
            font=("Arial", 10), relief="raised", bd=2,
            fg=color,
            command=lambda m=modulo: abrir(m)
        ).pack(pady=3)

    tk.Button(frm_b, text="Cerrar Sesion / Salir",
              width=36, pady=5, fg="red",
              command=salir).pack(pady=(12, 0))
