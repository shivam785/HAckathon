# Dummy in-memory database (no real DB needed)

students = [
    {"id": 1, "name": "Rahul", "marks": 92},
    {"id": 2, "name": "Amit", "marks": 85},
    {"id": 3, "name": "Priya", "marks": 95},
]


# Get all students
def get_all_students():
    return students


# Add a new student
def add_student(data):
    new_id = len(students) + 1
    data["id"] = new_id
    students.append(data)
    return data


# Find student by ID
def get_student_by_id(student_id):
    for student in students:
        if student["id"] == student_id:
            return student
    return None


# Delete student
def delete_student(student_id):
    global students
    students = [s for s in students if s["id"] != student_id]