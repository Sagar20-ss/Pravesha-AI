from database import add_student

success = add_student(
    "KUB23BCA050",      # student_id
    "Vijayalakshmi",    # full_name
    "BUS-01"            # bus_number
)

if success:
    print("Student added successfully")
else:
    print("Student already exists")
