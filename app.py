from flask import Flask, request, jsonify, render_template
import sqlite3

app = Flask(__name__)
DATABASE = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    with open('schema.sql', 'r') as f:
        conn.executescript(f.read())
    
    # Testing ke liye dummy data insert kar rahe hain (agar khali ho toh)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM restaurant_tables")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO restaurant_tables (table_number, capacity) VALUES (1, 2), (2, 4), (3, 6)")
        cursor.execute("INSERT INTO menu (name, price, category) VALUES ('Paneer Tikka', 250.0, 'Veg'), ('Chicken Biryani', 350.0, 'Non-Veg'), ('Cold Coffee', 120.0, 'Beverage')")
        cursor.execute("INSERT INTO inventory (item_name, quantity) VALUES ('Paneer', 10.0), ('Rice', 20.0), ('Coffee Beans', 5.0)")
        conn.commit()
    conn.close()

@app.route('/')
def home():
    return render_template('index.html')
# ------------------- 1. MENU APIs -------------------

# View Full Menu
@app.route('/api/menu', methods=['GET'])
def get_menu():
    conn = get_db_connection()
    menu_items = conn.execute('SELECT * FROM menu').fetchall()
    conn.close()
    return jsonify([dict(row) for row in menu_items])

# Add New Item to Menu
@app.route('/api/menu', methods=['POST'])
def add_menu_item():
    data = request.json
    name = data.get('name')
    price = data.get('price')
    category = data.get('category')
    
    conn = get_db_connection()
    conn.execute('INSERT INTO menu (name, price, category) VALUES (?, ?, ?)', (name, price, category))
    conn.commit()
    conn.close()
    return jsonify({"message": f"Menu item '{name}' added successfully!"}), 201


# ------------------- 2. RESERVATION APIs -------------------

# Book a Table (With Availability Check)
@app.route('/api/reservations', methods=['POST'])
def book_table():
    data = request.json
    customer_name = data.get('customer_name')
    table_number = data.get('table_number')
    reservation_time = data.get('reservation_time')
    
    conn = get_db_connection()
    
    # Check ki table exist karti hai aur available hai ya nahi
    table = conn.execute('SELECT * FROM restaurant_tables WHERE table_number = ?', (table_number,)).fetchone()
    
    if not table:
        conn.close()
        return jsonify({"error": "Table number does not exist!"}), 404
        
    if table['status'] == 'Booked':
        conn.close()
        return jsonify({"error": f"Table {table_number} is already booked!"}), 400
        
    # Table book karo aur status update karo
    conn.execute('INSERT INTO reservations (customer_name, table_id, reservation_time) VALUES (?, ?, ?)', 
                 (customer_name, table['id'], reservation_time))
    conn.execute('UPDATE restaurant_tables SET status = "Booked" WHERE id = ?', (table['id'],))
    
    conn.commit()
    conn.close()
    return jsonify({"message": f"Table {table_number} successfully booked for {customer_name}!"}), 201


# ------------------- 3. ORDER & INVENTORY APIs -------------------

# Place an Order & Auto-Update Inventory
@app.route('/api/orders', methods=['POST'])
def place_order():
    data = request.json
    table_number = data.get('table_number')
    dish_name = data.get('dish_name') # Processing simplicity ke liye single dish accept kar rahe hain
    quantity = data.get('quantity', 1)
    
    conn = get_db_connection()
    
    # Find table
    table = conn.execute('SELECT id FROM restaurant_tables WHERE table_number = ?', (table_number,)).fetchone()
    if not table:
        conn.close()
        return jsonify({"error": "Invalid table number"}), 404
        
    # Find dish price
    menu_item = conn.execute('SELECT price FROM menu WHERE name = ?', (dish_name,)).fetchone()
    if not menu_item:
        conn.close()
        return jsonify({"error": f"Dish '{dish_name}' not found in menu"}), 404
        
    total_amount = menu_item['price'] * quantity
    
    # Inventory check aur auto-update logic (Example: Paneer Tikka checks Paneer stock)
    ingredient_map = {
        "Paneer Tikka": "Paneer",
        "Chicken Biryani": "Rice",
        "Cold Coffee": "Coffee Beans"
    }
    
    required_ingredient = ingredient_map.get(dish_name)
    if required_ingredient:
        stock = conn.execute('SELECT quantity FROM inventory WHERE item_name = ?', (required_ingredient,)).fetchone()
        # Per dish 0.5 unit raw material consume hota hai man lete hain
        needed = 0.5 * quantity
        if not stock or stock['quantity'] < needed:
            conn.close()
            return jsonify({"error": f"Insufficient inventory for {dish_name}. Order canceled."}), 400
            
        # Inventory Deduct karo
        conn.execute('UPDATE inventory SET quantity = quantity - ? WHERE item_name = ?', (needed, required_ingredient))

    # Place Order
    conn.execute('INSERT INTO orders (table_id, total_amount, status) VALUES (?, ?, "Pending")', 
                 (table['id'], total_amount))
    
    conn.commit()
    conn.close()
    return jsonify({"message": f"Order placed for {dish_name}! Total: Rs.{total_amount}. Inventory auto-updated."}), 201

# View Current Inventory Status
@app.route('/api/inventory', methods=['GET'])
def get_inventory():
    conn = get_db_connection()
    items = conn.execute('SELECT * FROM inventory').fetchall()
    conn.close()
    return jsonify([dict(row) for row in items])


if __name__ == '__main__':
    init_db()
    app.run(debug=True)