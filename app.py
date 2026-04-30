import sqlite3
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  
DB_PATH = "company.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute("""CREATE TABLE IF NOT EXISTS employees(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        EmployeeName TEXT NOT NULL, 
        JobTitle TEXT NOT NULL, 
        TotalPay REAL NOT NULL, 
        Year INTEGER NOT NULL
    )""")
    
    sample_data = [
        ("Alice Johnson", "Software Engineer", 95000, 2023),
        ("Bob Smith", "Product Manager", 110000, 2023),
        ("Carol White", "Data Analyst", 78000, 2023),
        ("David Brown", "DevOps Engineer", 102000, 2023),
        ("Eva Martinez", "UX Designer", 88000, 2023),
        ("Frank Lee", "Backend Developer", 97000, 2023),
        ("Grace Kim", "Frontend Developer", 91000, 2023),
        ("Henry Wilson", "QA Engineer", 72000, 2023),
        ("Irene Chen", "Data Scientist", 115000, 2023),
        ("James Taylor", "Software Engineer", 98000, 2023),
        ("Karen Davis", "Product Manager", 105000, 2022),
        ("Liam Anderson", "DevOps Engineer", 99000, 2022),
        ("Alice Johnson", "Senior Engineer", 120000, 2022),
    ]
    
    cursor.execute("DELETE FROM employees")
    cursor.executemany("INSERT INTO employees (EmployeeName, JobTitle, TotalPay, Year) VALUES (?, ?, ?, ?)", sample_data)
    conn.commit()
    conn.close()


def dict_factory(cursor, row):
    fields = [column[0] for column in cursor.description]
    return {fields[i]: row[i] for i in range(len(fields))}


@app.route("/api/employees", methods=["GET"])
def get_employees():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = dict_factory
    cursor = conn.cursor()
    
    year = request.args.get('year')
    if year:
        cursor.execute("SELECT * FROM employees WHERE Year = ? ORDER BY TotalPay DESC", (year,))
    else:
        cursor.execute("SELECT * FROM employees ORDER BY Year DESC, TotalPay DESC")
    
    rows = cursor.fetchall()
    conn.close()
    
    employees = [dict(i) for i in rows]
    
    return jsonify({
        "count": len(employees),
        "employees": employees
    })


@app.route("/api/employees/search", methods=["GET"])
def search_employees():
    name = request.args.get('name', '')
    
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = dict_factory
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT EmployeeName, JobTitle, TotalPay, Year
        FROM employees
        WHERE LOWER(EmployeeName) LIKE LOWER(?)
    """, (f"%{name}%",))
    
    rows = cursor.fetchall()
    conn.close()
    
    employees = [dict(i) for i in rows]
    
    return jsonify({
        "query": name,
        "count": len(employees),
        "employees": employees
    })


@app.route("/api/employees/<int:emp_id>", methods=["GET"])
def get_employee(emp_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = dict_factory
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM employees WHERE id = ?", (emp_id,))
    emp = cursor.fetchone()
    conn.close()
    
    if not emp:
        return jsonify({'error': 'Сотрудник не найден'}), 404
    
    return jsonify(dict(emp))


if __name__ == "__main__":
    init_db()
    print("Server started!")
    print("API endpoints:")
    print("   GET    http://127.0.0.1:5000/api/employees")
    print("   GET    http://127.0.0.1:5000/api/employees/search?name=alice")
    print("   GET    http://127.0.0.1:5000/api/employees/{id}")
    app.run(debug=True, port=5000)