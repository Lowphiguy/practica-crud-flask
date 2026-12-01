
import mysql.connector

def obtener_conexion():
    return mysql.connector.connect(
        host="localhost",
        port=3307,
        user="root",
        password="",
        database="academico"
    )


def listar_carreras():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    try:
        cursor.execute("""
            SELECT c.id, c.nombre, c.descripcion,
                   COUNT(e.id) AS total_estudiantes
            FROM carreras c
            LEFT JOIN estudiantes e ON c.id = e.carrera_id
            GROUP BY c.id, c.nombre, c.descripcion
            ORDER BY c.id
        """)
        return cursor.fetchall()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


def obtener_carrera(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM carreras WHERE id = %s",
            (id,)
        )
        return cursor.fetchone()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


def crear_carrera(nombre, descripcion):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "INSERT INTO carreras (nombre, descripcion) VALUES (%s, %s)",
            (nombre, descripcion)
        )
        conexion.commit()
        return cursor.lastrowid

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


def actualizar_carrera(id, nombre, descripcion):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "UPDATE carreras SET nombre = %s, descripcion = %s WHERE id = %s",
            (nombre, descripcion, id)
        )
        conexion.commit()
        return cursor.rowcount > 0

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


def eliminar_carrera(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "SELECT COUNT(*) FROM estudiantes WHERE carrera_id = %s",
            (id,)
        )

        total = cursor.fetchone()[0]

        if total > 0:
            conexion.rollback()
            return False

        cursor.execute(
            "DELETE FROM carreras WHERE id = %s",
            (id,)
        )

        eliminado = cursor.rowcount > 0
        conexion.commit()

        return eliminado

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


def listar_estudiantes(busqueda="", carrera_id="", pagina=1, por_pagina=5):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    try:
        sql = """
            SELECT e.id, e.nombre, e.apellido, e.correo,
                   e.carrera_id, c.nombre AS carrera
            FROM estudiantes e
            INNER JOIN carreras c ON e.carrera_id = c.id
            WHERE (e.apellido LIKE %s OR e.correo LIKE %s)
        """

        parametros = [f"%{busqueda}%", f"%{busqueda}%"]

        if carrera_id:
            sql += " AND e.carrera_id = %s"
            parametros.append(carrera_id)

        sql += " ORDER BY e.id LIMIT %s OFFSET %s"

        offset = (pagina - 1) * por_pagina
        parametros.extend([por_pagina, offset])

        cursor.execute(sql, parametros)
        return cursor.fetchall()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


def contar_estudiantes(busqueda="", carrera_id=""):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        sql = """
            SELECT COUNT(*)
            FROM estudiantes e
            WHERE (e.apellido LIKE %s OR e.correo LIKE %s)
        """

        parametros = [f"%{busqueda}%", f"%{busqueda}%"]

        if carrera_id:
            sql += " AND e.carrera_id = %s"
            parametros.append(carrera_id)

        cursor.execute(sql, parametros)
        return cursor.fetchone()[0]

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()



def obtener_estudiante(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM estudiantes WHERE id = %s",
            (id,)
        )
        return cursor.fetchone()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


def crear_estudiante(nombre, apellido, correo, carrera_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO estudiantes (nombre, apellido, correo, carrera_id)
            VALUES (%s, %s, %s, %s)
            """,
            (nombre, apellido, correo, carrera_id)
        )
        conexion.commit()
        return cursor.lastrowid

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


def actualizar_estudiante(id, nombre, apellido, correo, carrera_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            """
            UPDATE estudiantes
            SET nombre = %s, apellido = %s, correo = %s, carrera_id = %s
            WHERE id = %s
            """,
            (nombre, apellido, correo, carrera_id, id)
        )
        conexion.commit()
        return cursor.rowcount > 0

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()


def eliminar_estudiante(id):
    conexion = obtener_conexion()
    cursor = conexion.cursor()

    try:
        cursor.execute(
            "DELETE FROM estudiantes WHERE id = %s",
            (id,)
        )

        eliminado = cursor.rowcount > 0
        conexion.commit()
        return eliminado

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()

def obtener_estudiantes_por_carrera(carrera_id):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, nombre, apellido, correo
            FROM estudiantes
            WHERE carrera_id = %s
            ORDER BY apellido, nombre
            """,
            (carrera_id,)
        )

        return cursor.fetchall()

    except Exception:
        conexion.rollback()
        raise

    finally:
        cursor.close()
        conexion.close()
