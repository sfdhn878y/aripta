import os
import sys

os.chdir(r"C:\Users\shubham\Downloads\arpita\Examination_portal")
sys.path.insert(0, r"C:\Users\shubham\Downloads\arpita\Examination_portal")

from app import app

c = app.test_client()
r = c.post("/login", json={"email": "admin@example.com", "password": "123"})
print("login", r.status_code, r.get_json())
token = r.get_json()["token"]
headers = {"Authorization": "Bearer " + token}

for path in ["/admin/dashboard", "/examiners", "/students", "/exams", "/allslots", "/bookings", "/courses"]:
    try:
        res = c.get(path, headers=headers)
        body = res.get_data(as_text=True)
        print(path, res.status_code, body[:500])
    except Exception as e:
        print(path, "EXC", type(e).__name__, e)
