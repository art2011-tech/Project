from flask import Flask, request, jsonify
from database import get_db
import bcrypt

app = Flask(__name__)


@app.route("/register", methods=["POST"])
def register():
    data = request.json

    username = data["username"]
    email = data["email"]
    password = data["password"]

    connection, cursor = get_db()

    cursor.execute(
        "SELECT id FROM users WHERE username = %s",
        (username,)
    )

    if cursor.fetchone():
        cursor.close()
        connection.close()
        return jsonify({"message": "Username already exists"}), 409

    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    cursor.execute(
        """
        INSERT INTO users (username, email, password)
        VALUES (%s, %s, %s)
        """,
        (username, email, hashed_password)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return jsonify({"message": "Registration successful"}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.json

    username = data["username"]
    password = data["password"]

    connection, cursor = get_db()

    cursor.execute(
        "SELECT id, password FROM users WHERE username = %s",
        (username,)
    )

    user = cursor.fetchone()

    cursor.close()
    connection.close()

    if user is None:
        return jsonify({"message": "User not found"}), 404

    if bcrypt.checkpw(
        password.encode("utf-8"),
        user[1].encode("utf-8")
    ):
        return jsonify({
            "message": "Login successful",
            "user_id": user[0],
            "username": username
        }), 200

    return jsonify({"message": "Incorrect password"}), 401


@app.route("/add", methods=["POST"])
def add_expense():
    data = request.json

    username = data["username"]
    amount = data["amount"]
    category = data["category"]

    connection, cursor = get_db()

    cursor.execute(
        """
        INSERT INTO expenses (username, amount, category)
        VALUES (%s, %s, %s)
        """,
        (username, amount, category)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return jsonify({"message": "Expense added successfully"}), 201

@app.route("/view", methods=["POST"])
def view_expenses():
    data = request.json
    username = data["username"]

    connection, cursor = get_db()

    cursor.execute(
        "SELECT id, amount, category FROM expenses WHERE username = %s",
        (username,)
    )

    expenses = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(expenses)


@app.route("/search", methods=["POST"])
def search_expense():
    data = request.json

    username = data["username"]
    category = data["category"]

    connection, cursor = get_db()

    cursor.execute(
        "SELECT id, amount, category FROM expenses WHERE username = %s AND category ILIKE %s",
        (username, category)
    )

    expenses = cursor.fetchall()

    cursor.close()
    connection.close()

    return jsonify(expenses)

@app.route("/edit", methods=["PUT"])
def edit_expense():
    data = request.json

    username = data["username"]
    expense_id = data["id"]
    amount = data["amount"]

    connection, cursor = get_db()

    cursor.execute(
        "UPDATE expenses SET amount = %s WHERE id = %s AND username = %s",
        (amount, expense_id, username)
    )

    changed = cursor.rowcount
    connection.commit()

    cursor.close()
    connection.close()

    if changed == 0:
        return jsonify({"message": "Expense not found"}), 404

    return jsonify({"message": "Expense updated successfully"})


@app.route("/delete", methods=["DELETE"])
def delete_expense():
    data = request.json

    username = data["username"]
    expense_id = data["id"]

    connection, cursor = get_db()

    cursor.execute(
        "DELETE FROM expenses WHERE id = %s AND username = %s",
        (expense_id, username)
    )

    deleted = cursor.rowcount
    connection.commit()

    cursor.close()
    connection.close()

    if deleted == 0:
        return jsonify({"message": "Expense not found"}), 404

    return jsonify({"message": "Expense deleted successfully"})


if __name__ == "__main__":
    app.run(debug=True)