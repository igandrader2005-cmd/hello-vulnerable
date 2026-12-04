from flask import Flask, request

app = Flask(__name__)

# VULNERABILIDAD (intencional): secreto escrito directamente en el codigo
app.config["SECRET_KEY"] = "clave-super-secreta-123"


@app.route("/")
def index():
    return '<h1>App vulnerable de prueba</h1><a href="/hello?name=visitante">Saludar</a>'


@app.route("/hello")
def hello():
    name = request.args.get("name", "visitante")
    # VULNERABILIDAD (intencional): la entrada del usuario se devuelve sin escapar (XSS reflejado)
    return "<h1>Hola, " + name + "!</h1>"


if __name__ == "__main__":
    # VULNERABILIDAD (intencional): modo debug activo y escucha en todas las interfaces
    app.run(host="0.0.0.0", port=5000, debug=True)
