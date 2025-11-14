

from faker import Faker
import csv
import random
import sqlite3
import pandas as pd
import os

fake = Faker()

# === STEP 1: GENERATE SYNTHETIC DATA (5 CSV FILES) ===

def generate_data():
    print("🛠 Generating synthetic data...")

    # 1. Products
    with open('products.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['product_id', 'name', 'category', 'price'])
        for i in range(1, 21):
            writer.writerow([i, fake.word(), random.choice(['Electronics', 'Clothing', 'Books', 'Home']), random.randint(100, 5000)])

    # 2. Customers
    with open('customers.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['customer_id', 'name', 'email', 'city'])
        for i in range(1, 21):
            writer.writerow([i, fake.name(), fake.email(), fake.city()])

    # 3. Orders
    with open('orders.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['order_id', 'customer_id', 'order_date'])
        for i in range(1, 31):
            writer.writerow([i, random.randint(1, 20), fake.date_this_year()])

    # 4. Order Items
    with open('order_items.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['item_id', 'order_id', 'product_id', 'quantity'])
        for i in range(1, 51):
            writer.writerow([i, random.randint(1, 30), random.randint(1, 20), random.randint(1, 5)])

    # 5. Reviews
    with open('reviews.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['review_id', 'product_id', 'rating', 'comment'])
        for i in range(1, 31):
            writer.writerow([i, random.randint(1, 20), random.randint(1, 5), fake.sentence()])

    print("✅ Synthetic e-commerce data generated successfully (5 CSV files).")


# === STEP 2: LOAD CSV DATA INTO SQLITE DATABASE ===

def load_to_sqlite():
    print("\n💾 Loading CSV data into SQLite database...")

    conn = sqlite3.connect('ecommerce.db')
    c = conn.cursor()

    # Drop tables if exist (for reruns)
    tables = ['products', 'customers', 'orders', 'order_items', 'reviews']
    for t in tables:
        c.execute(f"DROP TABLE IF EXISTS {t}")

    # Create tables
    c.execute('''CREATE TABLE products (
        product_id INTEGER PRIMARY KEY,
        name TEXT,
        category TEXT,
        price INTEGER
    )''')

    c.execute('''CREATE TABLE customers (
        customer_id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT,
        city TEXT
    )''')

    c.execute('''CREATE TABLE orders (
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER,
        order_date TEXT,
        FOREIGN KEY(customer_id) REFERENCES customers(customer_id)
    )''')

    c.execute('''CREATE TABLE order_items (
        item_id INTEGER PRIMARY KEY,
        order_id INTEGER,
        product_id INTEGER,
        quantity INTEGER,
        FOREIGN KEY(order_id) REFERENCES orders(order_id),
        FOREIGN KEY(product_id) REFERENCES products(product_id)
    )''')

    c.execute('''CREATE TABLE reviews (
        review_id INTEGER PRIMARY KEY,
        product_id INTEGER,
        rating INTEGER,
        comment TEXT,
        FOREIGN KEY(product_id) REFERENCES products(product_id)
    )''')

    # Helper function to load CSV to table
    def load_csv_to_table(csv_file, table_name):
        with open(csv_file, 'r') as f:
            reader = csv.reader(f)
            next(reader)  # Skip header
            rows = [tuple(row) for row in reader]
        placeholders = ','.join(['?'] * len(rows[0]))
        c.executemany(f"INSERT INTO {table_name} VALUES ({placeholders})", rows)

    load_csv_to_table('products.csv', 'products')
    load_csv_to_table('customers.csv', 'customers')
    load_csv_to_table('orders.csv', 'orders')
    load_csv_to_table('order_items.csv', 'order_items')
    load_csv_to_table('reviews.csv', 'reviews')

    conn.commit()
    conn.close()

    print("✅ Data successfully loaded into ecommerce.db (SQLite).")


# === STEP 3: RUN SQL QUERY TO JOIN MULTIPLE TABLES ===

def run_query():
    print("\n🧮 Running SQL JOIN query...")

    conn = sqlite3.connect('ecommerce.db')

    query = """
    SELECT
        c.name AS customer_name,
        p.name AS product_name,
        p.category,
        o.order_date,
        oi.quantity,
        p.price,
        (oi.quantity * p.price) AS total_price
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN products p ON oi.product_id = p.product_id
    ORDER BY o.order_date DESC
    LIMIT 10;
    """

    df = pd.read_sql_query(query, conn)
    print("✅ Joined Data (Sample Output):")
    print(df)

    conn.close()


# === RUN ALL STEPS IN ORDER ===

if __name__ == "__main__":
    generate_data()
    load_to_sqlite()
    run_query()
    print("\n🎯 All steps completed successfully!")
