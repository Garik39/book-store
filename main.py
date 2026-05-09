from flask import Flask, render_template, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
import os
import requests

app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_NAME = os.path.join(BASE_DIR, "site.db")

app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{DB_NAME}"
db = SQLAlchemy(app)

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
    date = db.Column(db.String(10))
    description = db.Column(db.String(300))

@app.route("/init")
def init_db():
    with app.app_context():
        db.create_all()
    return {"message": "DB initialized"}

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

@app.route("/")
def main():
    requests.get("http://localhost:5000/books")
    return render_template("main.html")

# CREATE user
@app.route("/users", methods=["POST"])
def create_user():
    data = request.get_json()

    name = data.get("name")
    age = data.get("age")

    new_user = User(name=name, age=age)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "id": new_user.id,
        "name": name,
        "age": age
    }), 201

@app.route("/books", methods=["POST"])
def create_book():
    data = request.get_json()

    author = data.get("author")
    title = data.get("title")
    date = data.get("date")
    description = data.get("description")

    new_book = Book(title=title, author = author,date = date ,description = description)
    db.session.add(new_book)
    db.session.commit()

    return jsonify({
        "id": new_book.id,
        "title": title,
        "author":author,
        "date":date,
        "description":description
    }), 201

@app.route("/users", methods=["GET"])
def get_users():
    users = User.query.all()
  
    return jsonify([
        {"id": u.id, "name": u.name, "age": u.age}
        for u in users
    ])

@app.route("/books", methods=["GET"])
def get_books():
    books = Book.query.all()
  
    return jsonify([
        {"id": u.id, "title": u.title, "author": u.author,"date":u.date,"description":u.description}
        for u in books
    ])

# READ single user
@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):

    users = User.query.all()
    users =  [
        {"id": u.id, "name": u.name, "age": u.age}
        for u in users
    ]

    for user in users:
        if user["id"] == user_id:
            return jsonify(dict(user))


    return {"error": "User not found"}, 404

@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):

    books = Book.query.all()
    books =  [
        {"id": u.id, "title": u.title, "author": u.author,"date":u.date,"description":u.description}
        for u in books
    ]

    for book in books:
        if book["id"] == book_id:
            return jsonify(dict(book))


    return {"error": "Book not found"}, 404

# UPDATE user
@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    data = request.get_json()

    user = db.session.get(User, user_id)

    if user is None:
        return {"error": "User not found"}, 404

    user.name = data.get("name", user.name)
    user.age = data.get("age", user.age)

    db.session.commit()

    return {"message": "User updated"}

@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    data = request.get_json()

    book = db.session.get(Book, book_id)

    if book is None:
        return {"error": "Book not found"}, 404

    book.title = data.get("tile", book.title)
    book.author = data.get("author", book.author)
    book.date = data.get("date",book.date)
    book.description = data.get("descrription",book.description)

    db.session.commit()

    return {"message": "Book updated"}
# DELETE user
@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    user = db.session.get(User, user_id)

    if user is None:
        return {"error": "User not found"}, 404

    db.session.delete(user)
    db.session.commit()

    return {"message": "User deleted"}

@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    book = db.session.get(Book, book_id)

    if book is None:
        return {"error": "User not found"}, 404

    db.session.delete(book)
    db.session.commit()

    return {"message": "Book deleted"}

if __name__ == "__main__":
    app.run(port=5000, host="0.0.0.0", debug=True)