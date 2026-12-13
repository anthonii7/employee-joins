import sqlite3

connection = sqlite3.connect(":memory:")
cursor = connection.cursor()
cursor.execute("PRAGMA foreign_keys = ON")

cursor.execute("""
    CREATE TABLE departments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        location TEXT NOT NULL
    )
""")
cursor.execute("""
    CREATE TABLE employees (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        role TEXT NOT NULL,
        salary REAL NOT NULL,
        department_id INTEGER,
        FOREIGN KEY (department_id) REFERENCES departments(id)
    )
""")
cursor.execute("""
    CREATE TABLE projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        employee_id INTEGER,
        FOREIGN KEY (employee_id) REFERENCES employees(id)
    )
""")

# Legal has no employees on purpose, so the LEFT JOIN in query 2 has something to show
departments = [
    ("Engineering", "Austin"),
    ("Marketing", "New York"),
    ("Sales", "Chicago"),
    ("Legal", "Seattle"),
]
cursor.executemany("INSERT INTO departments (name, location) VALUES (?, ?)", departments)

employees = [
    ("Maya Chen", "Backend Engineer", 115000, 1),
    ("Jordan Lee", "Frontend Engineer", 105000, 1),
    ("Priya Shah", "Engineering Manager", 140000, 1),
    ("Sam Ortiz", "Data Engineer", 120000, 1),
    ("Ava Brooks", "Marketing Lead", 95000, 2),
    ("Noah Kim", "Content Writer", 70000, 2),
    ("Liam Davis", "Account Executive", 85000, 3),
    ("Zoe Turner", "Sales Rep", 65000, 3),
]
cursor.executemany(
    "INSERT INTO employees (name, role, salary, department_id) VALUES (?, ?, ?, ?)", employees
)

# employee_id = the project lead
projects = [
    ("Payment API Rewrite", 1),
    ("Customer Dashboard", 2),
    ("Spring Campaign", 5),
    ("Data Warehouse Migration", 3),
    ("Q3 Enterprise Push", 7),
]
cursor.executemany("INSERT INTO projects (title, employee_id) VALUES (?, ?)", projects)
connection.commit()


# Query 1: every employee with their department (INNER JOIN)
print("=== Query 1: Employees and Their Departments ===")
cursor.execute("""
    SELECT e.name, e.role, d.name
    FROM employees e
    INNER JOIN departments d ON e.department_id = d.id
    ORDER BY d.name, e.name
""")
for name, role, department in cursor.fetchall():
    print(f"  {name} ({role}) - {department}")


# Query 2: every department, even ones with no employees (LEFT JOIN)
print("\n=== Query 2: All Departments and Their Employees ===")
cursor.execute("""
    SELECT d.name, d.location, e.name
    FROM departments d
    LEFT JOIN employees e ON e.department_id = d.id
    ORDER BY d.name, e.name
""")
for department, location, employee in cursor.fetchall():
    print(f"  {department} ({location}): {employee if employee else 'No employees'}")


# Query 3: every employee and the project they lead, even if they don't lead one (LEFT JOIN)
print("\n=== Query 3: Employees and the Projects They Lead ===")
cursor.execute("""
    SELECT e.name, p.title
    FROM employees e
    LEFT JOIN projects p ON p.employee_id = e.id
    ORDER BY e.name
""")
for name, project in cursor.fetchall():
    print(f"  {name}: {project if project else 'No project'}")


# Query 4: employees who don't lead any project (LEFT JOIN + IS NULL)
print("\n=== Query 4: Employees Not Leading a Project ===")
cursor.execute("""
    SELECT e.name, e.role
    FROM employees e
    LEFT JOIN projects p ON p.employee_id = e.id
    WHERE p.id IS NULL
    ORDER BY e.name
""")
for name, role in cursor.fetchall():
    print(f"  {name} ({role})")


# Query 5: every project with its lead and the lead's department (3 tables)
print("\n=== Query 5: Projects, Leads, and Departments ===")
cursor.execute("""
    SELECT p.title, e.name, d.name
    FROM projects p
    INNER JOIN employees e ON p.employee_id = e.id
    INNER JOIN departments d ON e.department_id = d.id
    ORDER BY d.name, p.title
""")
for project, lead, department in cursor.fetchall():
    print(f"  {project} - led by {lead} ({department})")

connection.close()
