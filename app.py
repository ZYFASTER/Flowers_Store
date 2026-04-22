from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'bu_flower_store_secret_key'

def get_db_connection():
    """Get database connection with cross-platform compatibility"""
    db_path = os.path.join(os.getcwd(), 'flowers_store.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database if it doesn't exist"""
    db_path = os.path.join(os.getcwd(), 'flowers_store.db')
    if not os.path.exists(db_path):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS Categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
        ''')
        
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS Flowers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category_id INTEGER NOT NULL,
            price REAL NOT NULL,
            stock INTEGER NOT NULL,
            description TEXT,
            FOREIGN KEY (category_id) REFERENCES Categories (id) ON DELETE CASCADE
        )
        ''')
        
        # Insert sample categories
        categories = [('Seasonal Flowers',), ('Exotic Flowers',), ('Indoor Plants',)]
        cursor.executemany('INSERT INTO Categories (name) VALUES (?)', categories)
        
        # Insert sample flowers
        flowers = [
            ('Rose', 1, 50.0, 100, 'Beautiful red rose'),
            ('Orchid', 2, 100.0, 50, 'Elegant orchid'),
            ('Sunflower', 1, 30.0, 200, 'Bright yellow sunflower'),
            ('Cactus', 3, 25.0, 75, 'Low-maintenance cactus'),
            ('Tulip', 1, 40.0, 150, 'Colorful tulip')
        ]
        cursor.executemany('INSERT INTO Flowers (name, category_id, price, stock, description) VALUES (?, ?, ?, ?, ?)', flowers)
        
        conn.commit()
        conn.close()

# ==================== HOME PAGE ====================
@app.route('/')
def index():
    """Display home page with all flowers as thumbnail cards"""
    conn = get_db_connection()
    flowers = conn.execute('''
        SELECT f.*, c.name as category_name 
        FROM Flowers f 
        JOIN Categories c ON f.category_id = c.id
        ORDER BY f.name
    ''').fetchall()
    conn.close()
    return render_template('index.html', flowers=flowers, page='home')

# ==================== FLOWERS CRUD ====================
@app.route('/flowers')
def flowers_list():
    """Display all flowers in table format"""
    conn = get_db_connection()
    flowers = conn.execute('''
        SELECT f.*, c.name as category_name 
        FROM Flowers f 
        JOIN Categories c ON f.category_id = c.id
        ORDER BY f.name
    ''').fetchall()
    conn.close()
    return render_template('index.html', flowers=flowers, page='flowers_list')

@app.route('/flowers/add', methods=['GET', 'POST'])
def add_flower():
    """Add a new flower"""
    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM Categories ORDER BY name').fetchall()
    
    if request.method == 'POST':
        name = request.form['name']
        category_id = request.form['category_id']
        price = request.form['price']
        stock = request.form['stock']
        description = request.form['description']
        
        try:
            conn.execute(
                'INSERT INTO Flowers (name, category_id, price, stock, description) VALUES (?, ?, ?, ?, ?)',
                (name, category_id, price, stock, description)
            )
            conn.commit()
            flash(f'Flower "{name}" added successfully!', 'success')
            return redirect(url_for('flowers_list'))
        except Exception as e:
            flash(f'Error adding flower: {str(e)}', 'error')
    
    conn.close()
    return render_template('index.html', page='flower_form', categories=categories)

@app.route('/flowers/edit/<int:id>', methods=['GET', 'POST'])
def edit_flower(id):
    """Edit an existing flower"""
    conn = get_db_connection()
    flower = conn.execute('SELECT * FROM Flowers WHERE id = ?', (id,)).fetchone()
    categories = conn.execute('SELECT * FROM Categories ORDER BY name').fetchall()
    
    if request.method == 'POST':
        name = request.form['name']
        category_id = request.form['category_id']
        price = request.form['price']
        stock = request.form['stock']
        description = request.form['description']
        
        try:
            conn.execute(
                'UPDATE Flowers SET name = ?, category_id = ?, price = ?, stock = ?, description = ? WHERE id = ?',
                (name, category_id, price, stock, description, id)
            )
            conn.commit()
            flash(f'Flower "{name}" updated successfully!', 'success')
            return redirect(url_for('flowers_list'))
        except Exception as e:
            flash(f'Error updating flower: {str(e)}', 'error')
    
    conn.close()
    return render_template('index.html', page='flower_form', flower=flower, categories=categories)

@app.route('/flowers/delete/<int:id>')
def delete_flower(id):
    """Delete a flower"""
    conn = get_db_connection()
    flower = conn.execute('SELECT name FROM Flowers WHERE id = ?', (id,)).fetchone()
    
    try:
        conn.execute('DELETE FROM Flowers WHERE id = ?', (id,))
        conn.commit()
        if flower:
            flash(f'Flower "{flower["name"]}" deleted successfully!', 'success')
    except Exception as e:
        flash(f'Error deleting flower: {str(e)}', 'error')
    
    conn.close()
    return redirect(url_for('flowers_list'))

# ==================== CATEGORIES CRUD ====================
@app.route('/categories')
def categories_list():
    """Display all categories"""
    conn = get_db_connection()
    categories = conn.execute('SELECT * FROM Categories ORDER BY name').fetchall()
    conn.close()
    return render_template('index.html', categories=categories, page='categories_list')

@app.route('/categories/add', methods=['GET', 'POST'])
def add_category():
    """Add a new category"""
    if request.method == 'POST':
        name = request.form['name']
        conn = get_db_connection()
        
        try:
            conn.execute('INSERT INTO Categories (name) VALUES (?)', (name,))
            conn.commit()
            flash(f'Category "{name}" added successfully!', 'success')
            return redirect(url_for('categories_list'))
        except sqlite3.IntegrityError:
            flash(f'Category "{name}" already exists!', 'error')
        except Exception as e:
            flash(f'Error adding category: {str(e)}', 'error')
        finally:
            conn.close()
    
    return render_template('index.html', page='category_form')

@app.route('/categories/edit/<int:id>', methods=['GET', 'POST'])
def edit_category(id):
    """Edit an existing category"""
    conn = get_db_connection()
    category = conn.execute('SELECT * FROM Categories WHERE id = ?', (id,)).fetchone()
    
    if request.method == 'POST':
        name = request.form['name']
        
        try:
            conn.execute('UPDATE Categories SET name = ? WHERE id = ?', (name, id))
            conn.commit()
            flash(f'Category "{name}" updated successfully!', 'success')
            return redirect(url_for('categories_list'))
        except sqlite3.IntegrityError:
            flash(f'Category "{name}" already exists!', 'error')
        except Exception as e:
            flash(f'Error updating category: {str(e)}', 'error')
    
    conn.close()
    return render_template('index.html', category=category, page='category_form')

@app.route('/categories/delete/<int:id>')
def delete_category(id):
    """Delete a category"""
    conn = get_db_connection()
    category = conn.execute('SELECT name FROM Categories WHERE id = ?', (id,)).fetchone()
    
    # Check if category has flowers
    flower_count = conn.execute('SELECT COUNT(*) as count FROM Flowers WHERE category_id = ?', (id,)).fetchone()
    
    if flower_count['count'] > 0:
        flash(f'Cannot delete category "{category["name"]}" - it has {flower_count["count"]} flower(s)!', 'error')
    else:
        try:
            conn.execute('DELETE FROM Categories WHERE id = ?', (id,))
            conn.commit()
            flash(f'Category "{category["name"]}" deleted successfully!', 'success')
        except Exception as e:
            flash(f'Error deleting category: {str(e)}', 'error')
    
    conn.close()
    return redirect(url_for('categories_list'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)