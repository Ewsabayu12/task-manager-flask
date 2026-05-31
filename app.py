from flask import (Flask,request, session, redirect, render_template,jsonify)
from models import db, User, Task

app = Flask(__name__)
app.secret_key = "rahasia_python"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False 
db.init_app(app)

with app.app_context():
    db.create_all()

@app.route("/")
def home():
    return """

    <h1>home</h1>
    <p>saya sedang belajar flask</p>
    """
@app.route("/about")
def about():
    return """
    <h1>about</h1>
    <p>ini website pertama saya</p>
    <a href="/">home</a>
    """

@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST" :
        bayu = request.form.get("bayu")
        return f"selamat datang {bayu}"
    return """
    <h1>contact<h1>
    <form method="POST">
        <input name="bayu">
        <button>kirim</button>
    </form>
    <br>
    <a href="/">home</a>
    """

@app.route("/api/users")
def api_users():
    semua_users = User.query.all()
    hasil = []
    for user in semua_users:
        hasil.append({
            "id": user.id,
            "username": user.username
        })
    return jsonify(hasil)

@app.route("/add_task", methods=["GET", "POST"])
def add_task():
    if 'user_id' not in session:
        return redirect('/login')
    if request.method == "POST" :
        isi_task = request.form.get("task", "").strip()
        if not isi_task:
            return "task tidak boleh kosong"
        if len(isi_task)< 4:
            return "task terlalu pendek"
        if not isi_task.strip():
            return "task tidak boleh kosong"
        if len(isi_task) > 50:
            return "task terlalu panjang"
        task_baru = Task(
           isi=isi_task,
           user_id = session['user_id']
        )
        db.session.add(task_baru)
        db.session.commit()
        return redirect("/dashboard")
    return """
    <form method="POST">
        <input name="task" placeholder = "isi task">
        <button>Tambah</button>
    </form>
    """

@app.route("/api/tasks", methods=["GET", "POST"])
def api_tasks():
    if request.method == "GET":
        semua_task = Task.query.all()
        hasil = []
        for task in semua_task:
            hasil.append({
                "id": task.id,
                "isi": task.isi,
                "user_id": task.user_id
            })
        print("GET BERHASIL")
        print(hasil)
        return jsonify(hasil)
  
    if request.method == "POST":
        print("POST MASUK")
        data = request.get_json()
        print(data)

        if not data :
            return jsonify({
                "error":"json kosong"
            })
            
        task_baru = Task(
            isi=data["isi"],
            user_id=session["user_id"]
        )
        db.session.add(task_baru)
        db.session.commit()
        print("TASK BERHASIL DISIMPAN")
        return jsonify({
            "message": "task berhasil dibuat"
        })

@app.route("/api/my-tasks")
def my_tasks():
    user_id = session.get('user_id')
    if not user_id :
        return jsonify({"error": "belum login"}),401
    tasks = Task.query.filter_by(user_id=user_id).all()
    return jsonify([
        {
            "id": t.id,
            "isi" : t.isi,
            "is_done": t.is_done
        }
        for t in tasks
    ])

@app.route("/api/tasks/<int:id>/toggle", methods=["PUT"])
def toggle_task(id):
    task = Task.query.get(id)

    if not task :
        return({"error": "task tidak ditemukan"}), 404
    task.is_done = not task.is_done
    db.session.commit()

    return jsonify({"message": "status berhasil diubah"})

@app.route("/api/tasks/<int:id>", methods=["PUT"])
def update_api_task(id):
    task = Task.query.get(id)

    if not task :
        return jsonify({
            "error": "task tidak ditemukan"
        })
    data = request.get_json()
    if not data or "isi" not in data :
        return jsonify({"error": "data tidak valid"}), 400
    
    task.isi = data["isi"]
    db.session.commit()
    return jsonify({
        "message": "task berhasil diupdate"
    })

@app.route("/username/<int:user_id>/tasks")
def task_user(user_id):
    data = Task.query.filter_by(user_id=user_id).all()
    return "<br>".join([f"{t.id}-{t.isi}"for t in data])

@app.route("/username/<int:id>")
def user_detail(id):
    user = User.query.get(id)
    if not user :
        return "User tidak ditemukan", 404
    tasks = Task.query.filter_by(user_id=id).all()
    return f"{user.username} punya task: {tasks}"

@app.route("/update_task/<int:id>", methods=["GET", "POST"])
def update_task(id):
    if "user_id" not in session:
        return redirect("/login")
    task = Task.query.get(id)
    if not task :
        return "Task tidak ditemukan"
    if task.user_id != session["user_id"]:
        return "akses ditolak"
    if request.method == ("POST"):
        isi_baru = request.form.get("task", "").strip()
        if not isi_baru:
            return "task tidak boleh kosong"
        if len(isi_baru) < 4:
            return "task terlalu pendek"
        if len(isi_baru) > 50:
            return "task terlalu panjang"

        task.isi = isi_baru
        db.session.commit()
        return redirect("/dashboard")
    return render_template("update_task.html", task=task)

@app.route ("/api/tasks/<int:id>", methods=["DELETE"])
def delete_task_api(id):
    task = Task.query.get(id)
    if not task :
        return jsonify({"error": "task tdk ditemukan"}), 404
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "task berhasil dihapus"})

@app.route("/delete_task/<int:id>")
def delete_task(id):
    if "user_id" not in session:
        return redirect("/login")
    task = Task.query.get(id)
    if not task:
        return "task tidak ditemukan"
    if task.user_id != session["user_id"]:
        return "akses ditolak"
    db.session.delete(task)
    db.session.commit()
    return redirect("/dashboard")

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password'].strip()
        if not username or not password :
            return"username/password tidak boleh kosong"

        #cek user sudah ada apa belum
        existing_user = User.query.filter_by(username=username).first()
        if existing_user :
            return "Username sudah di pakai!"
        # buat user baru 
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        return redirect('/login')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()
        if not user :
            return "User tidak ditemukan"
        if user.password != password:
            return "Password salah"
        session['user_id'] = user.id
        return redirect('/dashboard')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    user_id = session['user_id']
    tasks = Task.query.filter_by(user_id=user_id).all()
    return render_template('dashboard.html', tasks=tasks)

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect('/login')

@app.route("/API_PERTAMA")
def API_PERTAMA():
    return "api aktif" 
 
@app.route("/api/users/<int:id>", methods=["DELETE"])
def delete_user(id):
    user = User.query.get(id)
    if not user :
        return jsonify({"error": "user tidak ditemukan"}), 404
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "user berhasil dihapus"})

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    if not user:
        return jsonify({"error": "user tidak ditemukan"})
    if user.password != data['password']:
        return jsonify({"error": "password salah"})
    return jsonify({
        "message": "login berhasil",
        "user_id": user.id
    })

import os
print("CURRENT DIR:", os.getcwd())

if __name__ == "__main__": 
    app.run(debug=True)
