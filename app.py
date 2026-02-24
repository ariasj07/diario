from flask import Flask, render_template, request, flash, redirect
import os
import json
import pandas as pd
from datetime import datetime


app = Flask(__name__)
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.secret_key = "una_clave_secreta"  # necesario para usar flash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
def get_posts():
    with open("database.json", "r", encoding="utf-8") as file:
        data = json.load(file)  # carga JSON directamente
    data = [d for d in data if d["file"] in os.listdir(os.path.join(BASE_DIR, "templates/posts"))]
    data = [d for d in data if d["show"]]
    return list(reversed(data))  # devuelve una lista en orden invertido

@app.route("/")
def index():
    posts = get_posts()
    recent = posts[0] if posts else None  # asegura que haya al menos un post
    return render_template("index.html", recent=recent, data=posts)

@app.route("/posts/<id>/")
def show_post(id):
    data = get_posts()  # supongo que devuelve lista de posts

    # Limpiar id por si acaso
    cleaned_id = id.replace("\n", " ").replace("\r", " ")

    # Seleccionar el post actual
    selected = [post for post in data if post["file"] == cleaned_id]

    if not selected:
        return "Post no encontrado", 404

    # Los demás posts
    others = [post for post in data if post["file"] != cleaned_id]

    # Renderiza la plantilla directamente (sin redirect)
    return render_template(f"posts/{cleaned_id}", selected_info=selected, posts=others)

@app.after_request
def despues_de_request(response):

    if (
        request.method == "GET"
        and response.status_code == 200
        and not request.path.startswith("/static")
        and request.path != "/favicon.ico"
    ):

        utm_source = request.args.get("utm_source", "direct")

        log_data = {
            "date": datetime.now(),
            "ip": request.remote_addr,
            "utm_source": utm_source,
            "endpoint": request.path or "/"
        }

        try:
            df = pd.read_csv("logger.csv")
            df = pd.concat([df, pd.DataFrame([log_data])], ignore_index=True)
        except FileNotFoundError:
            df = pd.DataFrame([log_data])

        df.to_csv("logger.csv", index=False)

    return response


@app.route('/seccion/<id>/')
def selection(id):
    data = get_posts()
    print(id)
    data_selection = [d for d in data if id in d["tags"] ]
    return render_template("selected.html", data_selection=data_selection, posts=data[0:6], section_selected=id.capitalize())

@app.route("/suscribe", methods=["POST"])
def register_new_suscriber():
    email = request.form.get("email")
    origin = request.form.get("origin")
    df = pd.read_excel("suscribers.xlsx")

    # Verifica si el email ya está
    if email in df["email"].values:  # .values para evitar warning
        flash("Ya estás suscrito con este email!")
        return redirect(request.referrer or "/")

    # Crea la nueva fila como un diccionario
    to_append = {
        "date": datetime.now(),
        "email": email,
        "website": origin
    }

    # Añade la fila al DataFrame
    df = pd.concat([df, pd.DataFrame([to_append])], ignore_index=True)

    # Guarda el Excel actualizado
    df.to_excel("suscribers.xlsx", index=False)

    flash("Gracias por suscribirte!")  # mensaje temporal
    return redirect(request.referrer or "/")

@app.route("/nosotros")
def nosotros():
    data = get_posts()  # supongo que devuelve lista de posts

    return render_template("nosotros.html", posts=data[0:5])

@app.route("/opinion-guia")
def opinion_guia():
    data = get_posts()  # supongo que devuelve lista de posts

    return render_template("opinion-guia.html", posts=data[0:5])

if __name__ == "__main__":
    app.run(debug=True)
