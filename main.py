from flask import Flask, render_template, jsonify, request, send_file
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
import os
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)

# ---------------- DB CONFIG ----------------
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_NAME = os.path.join(BASE_DIR, "site.db")

app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_NAME}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------------- MODELS ----------------
class User(db.Model):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    age = db.Column(db.Integer)


class Book(db.Model):
    __tablename__ = "book"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    author = db.Column(db.String(100))
    date = db.Column(db.Date)
    description = db.Column(db.String(300))
    image = db.Column(db.String(300))
    pdf = db.Column(db.String(300))   # ✅ NEW FIELD


# ---------------- INIT DB ----------------
@app.route("/init")
def init_db():
    with app.app_context():
        db.create_all()
    return {"message": "DB initialized"}


# ---------------- TEST DB ----------------
@app.route('/test-db')
def test_db():
    try:
        db.session.execute(
            text("INSERT INTO user (name, age) VALUES (:name, :age)"),
            {"name": "Alice", "age": 25}
        )
        db.session.commit()
        return "Database connected ✅"
    except Exception as e:
        return f"Error: {e}"


# ---------------- HOME ----------------
@app.route("/")
def main():
    return render_template("main.html")


# ---------------- CREATE USER ----------------
@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()

    new_user = User(
        name=data.get("name"),
        age=data.get("age")
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "id": new_user.id,
        "name": new_user.name,
        "age": new_user.age
    }), 201


# ---------------- CREATE BOOK ----------------
@app.route("/books", methods=["POST"])
def create_book():

    title = request.form.get("title")
    author = request.form.get("author")
    date_str = request.form.get("date")
    description = request.form.get("description")

    # ✅ FIX DATE
    date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()

    image_file = request.files.get("image")
    pdf_file = request.files.get("pdf")

    image_path = ""
    pdf_path = ""

    # ---------------- IMAGE ----------------
    if image_file:
        filename = secure_filename(image_file.filename)
        upload_path = os.path.join("static", "uploads", filename)
        os.makedirs(os.path.dirname(upload_path), exist_ok=True)
        image_file.save(upload_path)
        image_path = upload_path

    # ---------------- PDF ----------------
    if pdf_file:
        pdf_filename = secure_filename(pdf_file.filename)
        pdf_upload_path = os.path.join("static", "pdfs", pdf_filename)
        os.makedirs(os.path.dirname(pdf_upload_path), exist_ok=True)
        pdf_file.save(pdf_upload_path)
        pdf_path = pdf_upload_path

    new_book = Book(
        title=title,
        author=author,
        date=date_obj,
        description=description,
        image=image_path,
        pdf=pdf_path
    )

    db.session.add(new_book)
    db.session.commit()

    return jsonify({
        "id": new_book.id,
        "title": new_book.title,
        "author": new_book.author,
        "date": str(new_book.date),
        "description": new_book.description,
        "image": new_book.image,
        "pdf": new_book.pdf
    }), 201


# ---------------- GET USERS ----------------
@app.route("/users", methods=["GET"])
def get_users():
    users = User.query.all()

    return jsonify([
        {"id": u.id, "name": u.name, "age": u.age}
        for u in users
    ])


# ---------------- GET BOOKS ----------------
@app.route("/books", methods=["GET"])
def get_books():
    books = Book.query.all()

    return jsonify([
        {
            "id": b.id,
            "title": b.title,
            "author": b.author,
            "date": str(b.date),
            "description": b.description,
            "image": b.image,
            "pdf": b.pdf
        }
        for b in books
    ])


# ---------------- GET SINGLE BOOK ----------------
@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    book = db.session.get(Book, book_id)

    if not book:
        return {"error": "Book not found"}, 404

    return jsonify({
        "id": book.id,
        "title": book.title,
        "author": book.author,
        "date": str(book.date),
        "description": book.description,
        "image": book.image,
        "pdf": book.pdf
    })


# ---------------- DOWNLOAD PDF ----------------
@app.route("/download/<int:book_id>")
def download_book(book_id):

    book = db.session.get(Book, book_id)

    if not book:
        return {"error": "Book not found"}, 404

    if not book.pdf:
        return {"error": "PDF not found"}, 404

    return send_file(
        book.pdf,
        as_attachment=True,
        download_name=f"{book.title}.pdf"
    )


# ---------------- UPDATE BOOK ----------------
@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):

    book = db.session.get(Book, book_id)

    if not book:
        return {"error": "Book not found"}, 404

    book.title = request.form.get("title", book.title)
    book.author = request.form.get("author", book.author)
    book.description = request.form.get("description", book.description)

    date_str = request.form.get("date")
    if date_str:
        book.date = datetime.strptime(date_str, "%Y-%m-%d").date()

    image_file = request.files.get("image")
    pdf_file = request.files.get("pdf")

    # IMAGE UPDATE
    if image_file:
        filename = secure_filename(image_file.filename)
        path = os.path.join("static", "uploads", filename)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        image_file.save(path)
        book.image = path

    # PDF UPDATE
    if pdf_file:
        pdf_filename = secure_filename(pdf_file.filename)
        pdf_path = os.path.join("static", "pdfs", pdf_filename)
        os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
        pdf_file.save(pdf_path)
        book.pdf = pdf_path

    db.session.commit()

    return {"message": "Book updated"}


# ---------------- DELETE BOOK ----------------
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):

    book = db.session.get(Book, book_id)

    if not book:
        return {"error": "Book not found"}, 404

    db.session.delete(book)
    db.session.commit()

    return {"message": "Book deleted"}


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(port=5000, host="0.0.0.0", debug=True)