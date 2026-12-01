
from flask import Flask, render_template, request, redirect, url_for, flash, abort
import mysql.connector
import db

app = Flask(__name__)
app.secret_key = "clave_practica_crud_flask"


@app.route("/")
def inicio():
    return redirect(url_for("listar_carreras"))


@app.route("/carreras")
def listar_carreras():
    carreras = db.listar_carreras()
    return render_template("carreras/lista.html", carreras=carreras)


@app.route("/carreras/nueva", methods=["GET", "POST"])
def crear_carrera():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()

        if not nombre:
            flash("El nombre de la carrera es obligatorio", "danger")
            return render_template("carreras/form.html", carrera=None)

        if len(nombre) > 100 or len(descripcion) > 255:
            flash("Se superó la longitud máxima permitida", "danger")
            return render_template("carreras/form.html", carrera=None)

        try:
            db.crear_carrera(nombre, descripcion)
            flash("Carrera creada correctamente", "success")
            return redirect(url_for("listar_carreras"))

        except mysql.connector.IntegrityError:
            flash("Ya existe una carrera con ese nombre", "danger")

        except Exception:
            flash("Ocurrió un error al crear la carrera", "danger")

        return render_template("carreras/form.html", carrera=None)

    return render_template("carreras/form.html", carrera=None)


@app.route("/carreras/<int:id>/editar", methods=["GET", "POST"])
def editar_carrera(id):
    carrera = db.obtener_carrera(id)

    if not carrera:
        abort(404)

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        descripcion = request.form.get("descripcion", "").strip()

        if not nombre:
            flash("El nombre de la carrera es obligatorio", "danger")
            return render_template("carreras/form.html", carrera=carrera)

        if len(nombre) > 100 or len(descripcion) > 255:
            flash("Se superó la longitud máxima permitida", "danger")
            return render_template("carreras/form.html", carrera=carrera)

        try:
            db.actualizar_carrera(id, nombre, descripcion)
            flash("Carrera actualizada correctamente", "success")
            return redirect(url_for("listar_carreras"))

        except mysql.connector.IntegrityError:
            flash("Ya existe una carrera con ese nombre", "danger")

        except Exception:
            flash("Ocurrió un error al actualizar la carrera", "danger")

        carrera["nombre"] = nombre
        carrera["descripcion"] = descripcion

    return render_template("carreras/form.html", carrera=carrera)


@app.route("/carreras/<int:id>/eliminar", methods=["POST"])
def eliminar_carrera(id):
    carrera = db.obtener_carrera(id)

    if not carrera:
        abort(404)

    try:
        eliminado = db.eliminar_carrera(id)

        if eliminado:
            flash("Carrera eliminada correctamente", "success")
        else:
            flash("No se puede eliminar: la carrera tiene estudiantes", "warning")

    except Exception:
        flash("Ocurrió un error al eliminar la carrera", "danger")

    return redirect(url_for("listar_carreras"))


@app.route("/carreras/<int:id>")
def detalle_carrera(id):
    carrera = db.obtener_carrera(id)

    if not carrera:
        abort(404)

    estudiantes = db.obtener_estudiantes_por_carrera(id)

    return render_template(
        "carreras/detalle.html",
        carrera=carrera,
        estudiantes=estudiantes
    )


@app.errorhandler(404)
def pagina_no_encontrada(error):
    return render_template("404.html"), 404



@app.route("/estudiantes")
def listar_estudiantes():
    busqueda = request.args.get("busqueda", "").strip()
    carrera_id = request.args.get("carrera_id", "")
    pagina = request.args.get("pagina", 1, type=int)

    if pagina < 1:
        pagina = 1

    por_pagina = 5

    total_estudiantes = db.contar_estudiantes(busqueda, carrera_id)
    total_paginas = (total_estudiantes + por_pagina - 1) // por_pagina

    if total_paginas > 0 and pagina > total_paginas:
        pagina = total_paginas

    estudiantes = db.listar_estudiantes(
        busqueda, carrera_id, pagina, por_pagina
    )

    carreras = db.listar_carreras()

    return render_template(
        "estudiantes/lista.html",
        estudiantes=estudiantes,
        carreras=carreras,
        busqueda=busqueda,
        carrera_id=carrera_id,
        pagina=pagina,
        total_paginas=total_paginas
    )



@app.route("/estudiantes/nuevo", methods=["GET", "POST"])
def crear_estudiante():
    carreras = db.listar_carreras()

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        correo = request.form.get("correo", "").strip()
        carrera_id = request.form.get("carrera_id", "").strip()

        if not nombre or not apellido or not correo or not carrera_id:
            flash("Todos los campos son obligatorios", "danger")
            return render_template("estudiantes/form.html", estudiante=None, carreras=carreras)

        if len(nombre) > 80 or len(apellido) > 80 or len(correo) > 120:
            flash("Se superó la longitud máxima permitida", "danger")
            return render_template("estudiantes/form.html", estudiante=None, carreras=carreras)

        if "@" not in correo or "." not in correo.split("@")[-1]:
            flash("Ingrese un correo electrónico válido", "danger")
            return render_template("estudiantes/form.html", estudiante=None, carreras=carreras)

        try:
            db.crear_estudiante(nombre, apellido, correo, carrera_id)
            flash("Estudiante creado correctamente", "success")
            return redirect(url_for("listar_estudiantes"))

        except mysql.connector.IntegrityError:
            flash("El correo ya existe o la carrera seleccionada no es válida", "danger")

        except Exception:
            flash("Ocurrió un error al crear el estudiante", "danger")

        return render_template("estudiantes/form.html", estudiante=None, carreras=carreras)

    return render_template("estudiantes/form.html", estudiante=None, carreras=carreras)


@app.route("/estudiantes/<int:id>/editar", methods=["GET", "POST"])
def editar_estudiante(id):
    estudiante = db.obtener_estudiante(id)

    if not estudiante:
        abort(404)

    carreras = db.listar_carreras()

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        apellido = request.form.get("apellido", "").strip()
        correo = request.form.get("correo", "").strip()
        carrera_id = request.form.get("carrera_id", "").strip()

        if not nombre or not apellido or not correo or not carrera_id:
            flash("Todos los campos son obligatorios", "danger")
            return render_template("estudiantes/form.html", estudiante=estudiante, carreras=carreras)

        if len(nombre) > 80 or len(apellido) > 80 or len(correo) > 120:
            flash("Se superó la longitud máxima permitida", "danger")
            return render_template("estudiantes/form.html", estudiante=estudiante, carreras=carreras)

        if "@" not in correo or "." not in correo.split("@")[-1]:
            flash("Ingrese un correo electrónico válido", "danger")
            return render_template("estudiantes/form.html", estudiante=estudiante, carreras=carreras)

        try:
            db.actualizar_estudiante(id, nombre, apellido, correo, carrera_id)
            flash("Estudiante actualizado correctamente", "success")
            return redirect(url_for("listar_estudiantes"))

        except mysql.connector.IntegrityError:
            flash("El correo ya existe o la carrera seleccionada no es válida", "danger")

        except Exception:
            flash("Ocurrió un error al actualizar el estudiante", "danger")

        estudiante.update({
            "nombre": nombre,
            "apellido": apellido,
            "correo": correo,
            "carrera_id": carrera_id
        })

    return render_template("estudiantes/form.html", estudiante=estudiante, carreras=carreras)


@app.route("/estudiantes/<int:id>/eliminar", methods=["POST"])
def eliminar_estudiante(id):
    estudiante = db.obtener_estudiante(id)

    if not estudiante:
        abort(404)

    try:
        if db.eliminar_estudiante(id):
            flash("Estudiante eliminado correctamente", "success")
        else:
            flash("No se pudo eliminar el estudiante", "warning")

    except Exception:
        flash("Ocurrió un error al eliminar el estudiante", "danger")

    return redirect(url_for("listar_estudiantes"))

if __name__ == "__main__":
    app.run(debug=True) 