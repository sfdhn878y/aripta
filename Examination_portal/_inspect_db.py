import sqlite3

c = sqlite3.connect(r"C:\Users\shubham\Downloads\arpita\Examination_portal\instance\exam.db")
cur = c.cursor()
tables = cur.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
print("TABLES", tables)
for (t,) in tables:
    n = cur.execute("SELECT COUNT(*) FROM " + t).fetchone()[0]
    print(t, n)
print("--- users ---")
for r in cur.execute("SELECT id, name, email, role FROM user"):
    print(r)
print("--- courses ---")
for r in cur.execute("SELECT id, course_code, course_name FROM course"):
    print(r)
print("--- exams ---")
for r in cur.execute("SELECT id, exam_name, course_id, status FROM exam"):
    print(r)
print("--- dup emails ---")
print(cur.execute("SELECT email, COUNT(*) FROM user GROUP BY email HAVING COUNT(*)>1").fetchall())
print("--- dup course codes ---")
print(cur.execute("SELECT course_code, COUNT(*) FROM course GROUP BY course_code HAVING COUNT(*)>1").fetchall())
print("--- dup exams ---")
print(cur.execute("SELECT exam_name, course_id, COUNT(*) FROM exam GROUP BY exam_name, course_id HAVING COUNT(*)>1").fetchall())
print("--- slots sample ---")
for r in cur.execute("SELECT id, exam_id, examiner_id, slot_date, start_time FROM slot"):
    print(r)
print("--- bookings ---")
for r in cur.execute("SELECT id, student_id, slot_id, status FROM booking"):
    print(r)
