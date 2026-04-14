"""
config/database_connection.py
Módulo de conexión a la base de datos MySQL para GymFit360.
"""

import mysql.connector
from mysql.connector import Error


def create_database_connection(host="localhost", port=3306, database="gymfit360",
                                user="root", password="Sena2025*"):
    """
    Crea y retorna una conexión activa a la base de datos MySQL.
    Retorna None si la conexión falla.
    """
    try:
        connection = mysql.connector.connect(
            host=host,
            port=port,
            database=database,
            user=user,
            password=password,
            autocommit=False
        )
        if connection.is_connected():
            return connection
    except Error as database_error:
        print(f"[DB ERROR] No se pudo conectar a MySQL: {database_error}")
        return None


def close_database_connection(connection):
    """
    Cierra la conexión a la base de datos si está activa.
    """
    if connection and connection.is_connected():
        connection.close()


def execute_query(connection, query, params=None):
    """
    Ejecuta una consulta de escritura (INSERT, UPDATE, DELETE).
    Retorna True si fue exitosa, False en caso contrario.
    """
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(query, params or ())
        connection.commit()
        return True
    except Error as query_error:
        connection.rollback()
        print(f"[QUERY ERROR] {query_error}")
        return False
    finally:
        if cursor:
            cursor.close()


def fetch_all_records(connection, query, params=None):
    """
    Ejecuta una consulta de lectura y retorna todos los registros.
    Retorna lista vacía en caso de error.
    """
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())
        return cursor.fetchall()
    except Error as fetch_error:
        print(f"[FETCH ERROR] {fetch_error}")
        return []
    finally:
        if cursor:
            cursor.close()


def fetch_one_record(connection, query, params=None):
    """
    Ejecuta una consulta de lectura y retorna un solo registro.
    Retorna None en caso de error.
    """
    cursor = None
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params or ())
        return cursor.fetchone()
    except Error as fetch_error:
        print(f"[FETCH ONE ERROR] {fetch_error}")
        return None


def get_last_inserted_id(connection, query, params=None):
    """
    Ejecuta un INSERT y retorna el ID del registro creado.
    Retorna None en caso de error.
    """
    cursor = None
    try:
        cursor = connection.cursor()
        cursor.execute(query, params or ())
        connection.commit()
        return cursor.lastrowid
    except Error as insert_error:
        connection.rollback()
        print(f"[INSERT ERROR] {insert_error}")
        return None
    finally:
        if cursor:
            cursor.close()
