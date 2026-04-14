"""
views/login_view.py
Ventana de login. Abre el menu si las credenciales son correctas.
"""

import tkinter as tk
from tkinter import messagebox
import mysql.connector


def open_login_window(root):
    """Abre la ventana de login sobre la raiz existente."""

    win = tk.Toplevel(root)
    win.title("GymFit360 — Inicio de Sesion")
    win.geometry("420x390")
    win.resizable(False, False)
    win.configure(bg="#f0f0f0")
    win.lift()
    win.focus_force()
    win.attributes('-topmost', True)
    win.after(200, lambda: win.attributes('-topmost', False))
    win.protocol("WM_DELETE_WINDOW", root.destroy)

    # ── Titulo ──
    tk.Label(win, text="GymFit360",
             font=("Arial", 22, "bold"),
             bg="#f0f0f0", fg="#1a1a2e").pack(pady=(20, 2))
    tk.Label(win, text="Sistema de Gestion de Gimnasio",
             font=("Arial", 10),
             bg="#f0f0f0", fg="#666").pack(pady=(0, 14))

    # ── Campos ──
    frm = tk.Frame(win, bg="#f0f0f0")
    frm.pack()

    def campo(fila, etiqueta, ocultar=False):
        tk.Label(frm, text=etiqueta, width=15,
                 anchor="w", bg="#f0f0f0").grid(row=fila, column=0, pady=5)
        opts = {"width": 24, "show": "*"} if ocultar else {"width": 24}
        e = tk.Entry(frm, **opts)
        e.grid(row=fila, column=1, pady=5, padx=4)
        return e

    e_usuario  = campo(0, "Usuario *")
    e_pass     = campo(1, "Contrasena *", ocultar=True)
    e_db_pass  = campo(2, "Contrasena DB *", ocultar=True)

    lbl_estado = tk.Label(win, text="", fg="red", bg="#f0f0f0",
                          font=("Arial", 9), wraplength=380)
    lbl_estado.pack(pady=6)

    btn = tk.Button(win, text="Ingresar", width=20, pady=6,
                    relief="raised", bd=2)
    btn.pack(pady=4)

    # ── Logica de login ──
    def intentar_login():
        usuario = e_usuario.get().strip()
        pasword = e_pass.get().strip()
        db_pass = e_db_pass.get().strip()

        host = "localhost"  # 🔒 fijo, el usuario no lo ve

        if not usuario or not pasword:
            lbl_estado.config(text="Ingrese usuario y contrasena.", fg="red")
            return

        btn.config(state="disabled", text="Conectando...")
        lbl_estado.config(text="Conectando a MySQL...", fg="blue")
        win.update()

        # Conectar a MySQL
        try:
            conn = mysql.connector.connect(
                host=host,
                database="gymfit360",
                user="root",
                password=db_pass,
                autocommit=False,
                connection_timeout=10,
                use_pure=True
            )
        except Exception as e:
            btn.config(state="normal", text="Ingresar")
            lbl_estado.config(
                text=f"No se pudo conectar: {e}", fg="red")
            return

        # Verificar usuario
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                "SELECT nombre_usuario, rol FROM usuarios "
                "WHERE nombre_usuario=%s AND contrasena=%s AND activo=1",
                (usuario, pasword)
            )
            registro = cur.fetchone()
            cur.close()
        except Exception as e:
            btn.config(state="normal", text="Ingresar")
            lbl_estado.config(text=f"Error al consultar: {e}", fg="red")
            try:
                conn.close()
            except:
                pass
            return

        if not registro:
            try:
                conn.close()
            except:
                pass
            btn.config(state="normal", text="Ingresar")
            lbl_estado.config(
                text="Usuario o contrasena incorrectos.", fg="red")
            return

        # Login exitoso
        win.destroy()
        from views.main_menu_view import open_main_menu_window
        open_main_menu_window(root, conn, registro["nombre_usuario"])

    btn.config(command=intentar_login)

    for e in [e_usuario, e_pass, e_db_pass]:
        e.bind("<Return>", lambda ev: intentar_login())

    e_usuario.focus_set()