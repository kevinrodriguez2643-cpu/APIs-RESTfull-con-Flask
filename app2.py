from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired
from werkzeug.security import generate_password_hash, check_password_hash

from bd import db  # ✅ Importa la instancia centralizada
from models import User  # ✅ Modelo separado
from api.routes import api_bp  # ✅ Blueprint RESTful

# Inicialización
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:mysqlkevin@localhost/juegos'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'clave_segura_para_formularios'

db.init_app(app)  # ✅ Vincula la instancia con la app
app.register_blueprint(api_bp)

# Configuración de Flask-Login
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.session_protection = 'strong'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Formularios
class LoginForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    remember_me = BooleanField('Recordarme')
    submit = SubmitField('Ingresar')

class RegisterForm(FlaskForm):
    username = StringField('Usuario', validators=[DataRequired()])
    password = PasswordField('Contraseña', validators=[DataRequired()])
    submit = SubmitField('Registrarse')

# Rutas de autenticación
@app.route("/auth/register", methods=["GET", "POST"])
@login_required
def register():
    if not current_user.is_admin:
        flash("Acceso denegado. Solo administradores pueden registrar usuarios.")
        return redirect(url_for("juegos"))

    form = RegisterForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash('El nombre de usuario ya existe.')
            return redirect(url_for('register'))
        new_user = User(username=form.username.data)
        new_user.password = form.password.data
        db.session.add(new_user)
        db.session.commit()
        flash('Registro exitoso. Ahora puedes iniciar sesión.')
        return redirect(url_for('login'))
    return render_template("register.html", form=form)

@app.route("/auth/login", methods=["GET", "POST"], endpoint='login')
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.verify_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            next_page = request.args.get('next')
            return redirect(next_page or url_for("juegos"))
        flash('Usuario o contraseña incorrectos.')
    return render_template("login.html", form=form)

@app.route("/auth/logout")
@login_required
def logout():
    logout_user()
    flash('Sesión cerrada correctamente.')
    return redirect(url_for("login"))

# Página principal redirige al login
@app.route("/")
def inicio():
    return redirect(url_for("login"))

@app.route("/juegos")
@login_required
def juegos():
    return render_template("juegos.html")

@app.route("/listado_juegos")
@login_required
def listado_juegos():
    juegos = []  # Reemplaza con controlador_juegos.obtener_juegos()
    return render_template("listado_juegos.html", juegos=juegos)

@app.route("/buscar_juego_por_id", methods=["POST"])
@login_required
def buscar_juego_por_id():
    id = request.form["id"]
    juego = None  # Reemplaza con controlador_juegos.obtener_juego_por_id(id)
    juegos = []   # Reemplaza con controlador_juegos.obtener_juegos()
    if juego:
        return render_template("listado_juegos.html", juego=juego, juegos=juegos)
    else:
        mensaje = f"No se encontró ningún juego con el ID {id}."
        return render_template("listado_juegos.html", mensaje=mensaje, juegos=juegos)

@app.route("/formulario_agregar_juego")
@login_required
def formulario_agregar_juego():
    return render_template("agregar_juego.html")

@app.route("/guardar_juego", methods=["POST"])
@login_required
def guardar_juego():
    nombre = request.form["nombre"]
    descripcion = request.form["descripcion"]
    precio = request.form["precio"]
    # controlador_juegos.insertar_juego(nombre, descripcion, precio)
    return redirect(url_for("listado_juegos"))

@app.route("/formulario_editar_juego/<int:id>")
@login_required
def editar_juego(id):
    juego = None  # Reemplaza con controlador_juegos.obtener_juego_por_id(id)
    return render_template("editar_juego.html", juego=juego)

@app.route("/actualizar_juego", methods=["POST"])
@login_required
def actualizar_juego():
    id = request.form["id"]
    nombre = request.form["nombre"]
    descripcion = request.form["descripcion"]
    precio = request.form["precio"]
    # controlador_juegos.actualizar_juego(nombre, descripcion, precio, id)
    return redirect(url_for("listado_juegos"))

@app.route("/eliminar_juego", methods=["POST"])
@login_required
def eliminar_juego():
    id = request.form["id"]
    # controlador_juegos.eliminar_juego(id)
    return redirect(url_for("listado_juegos"))

# Ruta temporal para crear el usuario Kevin como administrador
@app.route("/crear_usuario_kevin")
def crear_usuario_kevin():
    user = User.query.filter_by(username='Kevin').first()
    if user:
        db.session.delete(user)
        db.session.commit()
    nuevo = User(username='Kevin', is_admin=True)
    nuevo.password = 'kevin664'
    db.session.add(nuevo)
    db.session.commit()
    return "✅ Usuario 'Kevin' creado como administrador con contraseña 'kevin664'."

# Inicializar base de datos y ejecutar
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=8000)