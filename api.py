import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from student import Student, Course


courses = {
    "AII003": Course("AII003", "Software Design", 4),
    "AII001": Course("AII001", "Database Systems", 3),
    "AII002": Course("AII002", "Software Testing", 3),
}

s1 = Student("20230526", "Ahmet Atmaca", "20230526@std.neu.edu.tr", "Software Engineering")
s1.enroll(courses["AII003"])
s1.enroll(courses["AII001"])
s1.set_gpa(3.45)

s2 = Student("20230458", "xxx", "xxx@std.neu.edu.tr", "Software Engineering")
s2.enroll(courses["AII003"])
s2.set_gpa(3.10)

students = {
    s1.get_student_id(): s1,
    s2.get_student_id(): s2,
}


def student_to_dict(s):
    return {
        "student_id": s.get_student_id(),
        "name": s.get_name(),
        "email": s.get_email(),
        "department": s.get_department(),
        "gpa": s.get_gpa(),
        "courses": [c.get_code() for c in s.get_courses()],
    }


class StudentHandler(BaseHTTPRequestHandler):
    def send_json(self, code, data):
        body = json.dumps(data).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_json(self):
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self):
        parts = self.path.strip("/").split("/")
        if parts == ["students"]:
            self.send_json(200, [student_to_dict(s) for s in students.values()])
        elif len(parts) == 2 and parts[0] == "students":
            s = students.get(parts[1])
            if not s:
                self.send_json(404, {"error": "student not found"})
                return
            self.send_json(200, student_to_dict(s))
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path.strip("/") != "students":
            self.send_json(404, {"error": "not found"})
            return
        data = self.read_json()
        sid = data.get("student_id")
        name = data.get("name")
        email = data.get("email")
        dept = data.get("department")
        if not sid or not name or not email or not dept:
            self.send_json(400, {"error": "missing fields"})
            return
        if sid in students:
            self.send_json(409, {"error": "student already exists"})
            return
        s = Student(sid, name, email, dept)
        if "gpa" in data:
            s.set_gpa(float(data["gpa"]))
        students[sid] = s
        self.send_json(201, student_to_dict(s))

    def do_PUT(self):
        parts = self.path.strip("/").split("/")
        if len(parts) != 2 or parts[0] != "students":
            self.send_json(404, {"error": "not found"})
            return
        s = students.get(parts[1])
        if not s:
            self.send_json(404, {"error": "student not found"})
            return
        data = self.read_json()
        if "email" in data:
            s.set_email(data["email"])
        if "gpa" in data:
            gpa = float(data["gpa"])
            if not (0.0 <= gpa <= 4.0):
                self.send_json(400, {"error": "gpa must be between 0.0 and 4.0"})
                return
            s.set_gpa(gpa)
        if "enroll" in data and data["enroll"] in courses:
            s.enroll(courses[data["enroll"]])
        if "drop" in data and data["drop"] in courses:
            s.drop(courses[data["drop"]])
        self.send_json(200, student_to_dict(s))

    def do_DELETE(self):
        parts = self.path.strip("/").split("/")
        if len(parts) != 2 or parts[0] != "students":
            self.send_json(404, {"error": "not found"})
            return
        if parts[1] not in students:
            self.send_json(404, {"error": "student not found"})
            return
        del students[parts[1]]
        self.send_json(200, {"deleted": parts[1]})


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8000), StudentHandler)
    print("Server running on http://127.0.0.1:8000")
    server.serve_forever()
