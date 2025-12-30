import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)

# Initialize database
def init_db():
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT NOT NULL,
            email TEXT NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    cursor.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                   ('admin', 'admin@example.com', 'admin123'))
    cursor.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                   ('john', 'john@example.com', 'john456'))
    conn.commit()
    conn.close()

# VULNERABLE: SQL Injection vulnerability
@app.route('/login', methods=['POST'])
def login():
    username = request.form.get('username')
    password = request.form.get('password')
    
    # BAD: Direct string concatenation in SQL query
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    cursor.execute(query)
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return jsonify({'success': True, 'message': 'Login successful', 'user': user[1]})
    else:
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

# VULNERABLE: SQL Injection in search
@app.route('/search', methods=['GET'])
def search():
    search_term = request.args.get('q', '')
    
    # BAD: Unsanitized user input in SQL query
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    query = f"SELECT username, email FROM users WHERE username LIKE '%{search_term}%'"
    cursor.execute(query)
    results = cursor.fetchall()
    conn.close()
    
    return jsonify({'results': results})

# VULNERABLE: Direct query execution
@app.route('/user/<user_id>', methods=['GET'])
def get_user(user_id):
    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    
    # BAD: No input validation
    query = f"SELECT username, email FROM users WHERE id = {user_id}"
    cursor.execute(query)
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return jsonify({'username': user[0], 'email': user[1]})
    else:
        return jsonify({'error': 'User not found'}), 404

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)