
from flask import Flask, request, render_template_string
import sqlite3
from datetime import date

app = Flask(__name__)

# Database connection
def connect_db():
    return sqlite3.connect("smart_shelf.db")


# Create database table
def create_table():
    conn = connect_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price REAL NOT NULL,
            expiry_date TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        name = request.form["name"]
        category = request.form["category"]
        quantity = request.form["quantity"]
        price = request.form["price"]
        expiry = request.form["expiry"]

        if not name.strip():
            return "Product name is required!"

        conn = connect_db()

        conn.execute("""
            INSERT INTO products
            (name, category, quantity, price, expiry_date)
            VALUES (?, ?, ?, ?, ?)
        """, (name, category, quantity, price, expiry))

        conn.commit()
        conn.close()

    conn = connect_db()

    products = conn.execute(
        "SELECT * FROM products ORDER BY id DESC"
    ).fetchall()

    conn.close()

    total = len(products)

    expired = 0
    for product in products:
        if product[5] < date.today().isoformat():
            expired += 1

    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Smart Shelf</title>

        <style>
            body {
                font-family: Arial;
                background: #f1f5f9;
                padding: 30px;
            }

            h1 {
                color: #2563eb;
                text-align: center;
            }

            .container {
                background: white;
                padding: 25px;
                border-radius: 12px;
                max-width: 850px;
                margin: auto;
            }

            input, select {
                width: 100%;
                padding: 12px;
                margin: 8px 0 15px;
                box-sizing: border-box;
                border: 1px solid #ccc;
                border-radius: 6px;
            }

            button {
                background: #2563eb;
                color: white;
                padding: 12px 20px;
                border: none;
                border-radius: 6px;
                cursor: pointer;
            }

            button:hover {
                background: #1d4ed8;
            }

            .cards {
                display: flex;
                gap: 15px;
                margin: 20px 0;
            }

            .card {
                flex: 1;
                background: #dbeafe;
                padding: 15px;
                text-align: center;
                border-radius: 8px;
            }

            table {
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
            }

            th, td {
                padding: 12px;
                border: 1px solid #ddd;
                text-align: center;
            }

            th {
                background: #2563eb;
                color: white;
            }
        </style>
    </head>

    <body>

    <div class="container">

        <h1>🧺 SMART SHELF</h1>

        <p style="text-align:center;">
            Smart Product Inventory Management System
        </p>

        <div class="cards">

            <div class="card">
                <h3>Total Products</h3>
                <h2>{{ total }}</h2>
            </div>

            <div class="card">
                <h3>Expired Products</h3>
                <h2>{{ expired }}</h2>
            </div>

        </div>

        <h2>Add New Product</h2>

        <form method="POST">

            <label>Product Name</label>
            <input type="text" name="name"
                   placeholder="Enter product name" required>

            <label>Category</label>
            <select name="category" required>
                <option value="Food">Food</option>
                <option value="Grocery">Grocery</option>
                <option value="Medicine">Medicine</option>
                <option value="Cosmetics">Cosmetics</option>
                <option value="Others">Others</option>
            </select>

            <label>Quantity</label>
            <input type="number" name="quantity"
                   min="1" placeholder="Enter quantity" required>

            <label>Price (₹)</label>
            <input type="number" name="price"
                   min="0" step="0.01"
                   placeholder="Enter price" required>

            <label>Expiry Date</label>
            <input type="date" name="expiry" required>

            <button type="submit">Add Product</button>

        </form>

        <h2>Product Inventory</h2>

        <table>

            <tr>
                <th>ID</th>
                <th>Name</th>
                <th>Category</th>
                <th>Quantity</th>
                <th>Price</th>
                <th>Expiry</th>
            </tr>

            {% for p in products %}

            <tr>
                <td>{{ p[0] }}</td>
                <td>{{ p[1] }}</td>
                <td>{{ p[2] }}</td>
                <td>{{ p[3] }}</td>
                <td>₹{{ p[4] }}</td>
                <td>{{ p[5] }}</td>
            </tr>

            {% endfor %}

        </table>

    </div>

    </body>
    </html>
    """

    return render_template_string(
        html,
        products=products,
        total=total,
        expired=expired
    )
if __name__ == "__main__":
    create_table()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
    