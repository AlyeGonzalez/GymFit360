"""
main.py - GymFit360
Punto de entrada. Solo arranca la aplicacion.
"""

import sys
import tkinter as tk
from tkinter import messagebox


# Verificar dependencia
try:
    import mysql.connector
except ImportError:
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("Error",
        "Falta instalar:\n\npip install mysql-connector-python")
    sys.exit(1)


def main():
    root = tk.Tk()
    root.withdraw()

    from views.login_view import open_login_window
    open_login_window(root)

    root.mainloop()


if __name__ == "__main__":
    main()