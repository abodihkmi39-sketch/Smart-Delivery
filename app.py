from flask import Flask, send_from_directory, render_template_string, abort
import mysql.connector
from getpass import getpass

app = Flask(__name__)

password = getpass("Enter MySQL password: ")

def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password=password,
        database="smart_delivery"
    )

@app.route("/")
def home():
    return send_from_directory(app.root_path, "index.html")

@app.route("/style.css")
def css():
    return send_from_directory(app.root_path, "style.css")

@app.route("/test-db")
def test_db():
    db = connect_db()
    db.close()
    return "Database connected successfully!"

@app.route("/<table>")
def show_data(table):
    allowed = ["customers", "orders", "drivers", "payments"]

    if table not in allowed:
        abort(404)

    db = connect_db()
    cursor = db.cursor()

    try:
        cursor.execute(f"SELECT * FROM `{table}`")
        rows = cursor.fetchall()
        columns = cursor.column_names
    finally:
        cursor.close()
        db.close()

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>{{ table.title() }}</title>
        <link rel="stylesheet" href="/style.css">
        <style>
            table {
                width: 95%;
                margin: 30px auto;
                border-collapse: collapse;
                background: white;
            }
            th, td {
                padding: 15px;
                border: 1px solid #ddd;
            }
            th {
                background: #2563eb;
                color: white;
            }
            tr:hover {
                background: #e2e8f0;
            }
        </style>
    </head>
    <body>
        <header>
            <h1>Smart Delivery</h1>
            <p>{{ table.title() }}</p>
        </header>
        <nav>
            <a href="/">Home</a>
            <a href="/customers">Customers</a>
            <a href="/orders">Orders</a>
            <a href="/drivers">Drivers</a>
            <a href="/payments">Payments</a>
        </nav>
        <main style="overflow-x:auto">
            <h2>{{ table.title() }} Records</h2>
            <table>
                <tr>
                    {% for column in columns %}
                    <th>{{ column }}</th>
                    {% endfor %}
                </tr>
                {% for row in rows %}
                <tr>
                    {% for value in row %}
                    <td>{{ value }}</td>
                    {% endfor %}
                </tr>
                {% endfor %}
            </table>
        </main>
    </body>
    </html>
    """, table=table, columns=columns, rows=rows)

if __name__ == "__main__":
    app.run(port=5000)