from flask import Flask, jsonify, request, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime, date, timedelta
from celery import Celery
from celery.schedules import crontab
import jwt
import json
import os
import smtplib
from email.mime.text import MIMEText

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///exam.db'
app.config['SECRET_KEY'] = 'emp-v2-secret-key-please-change!'
db = SQLAlchemy(app)
CORS(app)

import redis
cache = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True, protocol=2)

celery = Celery('app', broker='redis://localhost:6379/1', backend='redis://localhost:6379/2')
celery.conf.beat_schedule = {
    'daily-reminder': {
        'task': 'daily_reminder',
        'schedule': crontab(hour=18, minute=0),
    },
    'monthly-report': {
        'task': 'monthly_report',
        'schedule': crontab(day_of_month='1', hour=9, minute=0),
    },
}
celery.conf.timezone = 'Asia/Kolkata'

SMTP_HOST = 'localhost'
SMTP_PORT = 1025
SMTP_USER = ''
SMTP_PASS = ''

#----- User model------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    password = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # admin, student, examiner
    ph_no = db.Column(db.String(15), nullable=True)
    dept = db.Column(db.String(50), nullable=True)

#----Course model-----
class Course(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), nullable=False)
    course_name = db.Column(db.String(100), nullable=False)
    course_description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False)  # active or inactive
    dept = db.Column(db.String(50), nullable=True)

#----- Examination model---
class Exam(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    exam_name = db.Column(db.String(120), nullable=False)
    exam_description = db.Column(db.Text, nullable=True)
    exam_type = db.Column(db.String(50), nullable=False)  # Viva, Practical, Project Demo, Assessment
    duration = db.Column(db.Integer, nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    student_booking_start = db.Column(db.DateTime, nullable=False)
    student_booking_end = db.Column(db.DateTime, nullable=False)
    slot_create_start = db.Column(db.DateTime, nullable=False)
    slot_create_end = db.Column(db.DateTime, nullable=False)
    exam_start_date = db.Column(db.DateTime, nullable=False)
    exam_end_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(30), nullable=False)  # Draft, Slot Creation, Booking Open, Closed, Completed
    course_id = db.Column(db.Integer, db.ForeignKey('course.id'), nullable=False)
    course = db.relationship('Course', backref='exams')

#---Rubric model--
class Rubric(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    criterion_name = db.Column(db.String(120), nullable=False)
    max_marks = db.Column(db.Integer, nullable=False)
    weightage = db.Column(db.Integer, nullable=False)
    description = db.Column(db.Text, nullable=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exam.id'), nullable=False)
    exam = db.relationship('Exam', backref='rubrics')

#--Examiner profile model--
class ExaminerProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    department = db.Column(db.String(100), nullable=False)
    specialization = db.Column(db.String(100), nullable=False)
    ph_no = db.Column(db.String(15), nullable=True)
    achievements = db.Column(db.Text, nullable=True)
    user = db.relationship('User', backref=db.backref('examiner_profile', uselist=False))

#--student profile--
class StudentProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    department = db.Column(db.String(100), nullable=False)
    session = db.Column(db.Integer, nullable=False)
    ph_no = db.Column(db.String(15), nullable=True)
    user = db.relationship('User', backref=db.backref('student_profile', uselist=False))

#--slot--
class Slot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exam.id'), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    slot_date = db.Column(db.Date, nullable=False)
    start_time = db.Column(db.String(10), nullable=False)
    end_time = db.Column(db.String(10), nullable=False)
    max_students = db.Column(db.Integer, nullable=False)
    available_seats = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False)  # Available, Full, Cancelled, Completed
    meeting_link = db.Column(db.String(200), nullable=True)
    exam = db.relationship('Exam', backref='slots')
    examiner = db.relationship('User', backref='slots')

#--booking--
class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey('slot.id'), nullable=False)
    booking_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False)  # Booked, Cancelled, Completed
    student = db.relationship('User', backref='bookings')
    slot = db.relationship('Slot', backref='bookings')

#--evaluation--
class Evaluation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey('booking.id'), nullable=False, unique=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    examiner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    total_marks = db.Column(db.Integer, nullable=False)
    remarks = db.Column(db.Text, nullable=True)
    evaluation_date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False)  # Submitted, Published
    booking = db.relationship('Booking', backref=db.backref('evaluation', uselist=False))
    student = db.relationship('User', foreign_keys=[student_id], backref='student_evaluations')
    examiner = db.relationship('User', foreign_keys=[examiner_id], backref='examiner_evaluations')


#-------------Routes------------
@app.route('/')
def index():
    return jsonify({'message': 'Examination Management Portal API'})

## Signup - students only ##
@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    old_user = User.query.filter_by(email=data['email']).first()
    if old_user:
        return jsonify({'message': 'User already exists'})
    new_user = User(name=data['username'],
                    email=data['email'],
                    password=data['password'],
                    role='student',
                    ph_no=data.get('ph_no'),
                    dept=data.get('dept'))
    db.session.add(new_user)
    db.session.commit()
    dept = data.get('dept')
    if not dept:
        dept = 'General'
    profile = StudentProfile(user_id=new_user.id, department=dept, session=datetime.now().year, ph_no=data.get('ph_no'))
    db.session.add(profile)
    db.session.commit()
    return jsonify({'message': 'user registered '})

## Login ##
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(email=data['email']).first()
    if not user:
        return jsonify({'message': 'user nit found'})
    if user.password != data['password']:
        return jsonify({'message': 'Invalid password'})
    token = jwt.encode({'id': user.id, 'role': user.role, 'exp': datetime.utcnow() + timedelta(hours=8)}, app.config['SECRET_KEY'], algorithm='HS256')
    return jsonify({'message': 'Login successful', 'token': token, 'role': user.role, 'name': user.name, 'id': user.id})

#--ADD COURSE---
@app.route('/addcourse', methods=['POST'])
def add_course():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    new_course = Course(course_code=data['course_code'],
                        course_name=data['course_name'],
                        course_description=data.get('description'),
                        status=data['status'],
                        dept=data.get('dept'))
    db.session.add(new_course)
    db.session.commit()
    return jsonify({'message': 'Course added successfully', 'id': new_course.id})

@app.route('/updatecourse', methods=['POST'])
def update_course():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    course = Course.query.filter_by(id=data['id']).first()
    if not course:
        return jsonify({'message': 'course not found'})
    course.course_code = data['course_code']
    course.course_name = data['course_name']
    course.course_description = data.get('description')
    course.status = data['status']
    course.dept = data.get('dept')
    db.session.commit()
    return jsonify({'message': 'course updated'})

@app.route('/deletecourse', methods=['POST'])
def delete_course():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    course = Course.query.filter_by(id=data['id']).first()
    if not course:
        return jsonify({'message': 'course not found'})
    if len(course.exams) > 0:
        return jsonify({'message': 'course has examinations'})
    db.session.delete(course)
    db.session.commit()
    return jsonify({'message': 'course removed'})

@app.route('/courses', methods=['GET'])
def get_courses():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    courses = Course.query.all()
    data = []
    for c in courses:
        data.append({
            'id': c.id,
            'course_code': c.course_code,
            'course_name': c.course_name,
            'description': c.course_description,
            'status': c.status,
            'dept': c.dept
        })
    return jsonify(data)

#--- Add Exam--
@app.route('/addexam', methods=['POST'])
def add_exam():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    allowed = ['Viva', 'Practical', 'Project Demo', 'Assessment']
    if data['exam_type'] not in allowed:
        return jsonify({'message': 'invalid exam type'})
    status = data.get('status')
    if not status:
        status = 'Draft'
    new_exam = Exam(exam_name=data['exam_name'],
                    exam_description=data.get('exam_description'),
                    exam_type=data['exam_type'],
                    duration=int(data['duration']),
                    max_marks=int(data['max_marks']),
                    student_booking_start=datetime.fromisoformat(data['student_booking_start']),
                    student_booking_end=datetime.fromisoformat(data['student_booking_end']),
                    slot_create_start=datetime.fromisoformat(data['slot_create_start']),
                    slot_create_end=datetime.fromisoformat(data['slot_create_end']),
                    exam_start_date=datetime.fromisoformat(data['exam_start_date']),
                    exam_end_date=datetime.fromisoformat(data['exam_end_date']),
                    status=status,
                    course_id=int(data['course_id']))
    db.session.add(new_exam)
    db.session.commit()
    cache.delete('exams_all')
    return jsonify({'message': 'exam added', 'id': new_exam.id})

@app.route('/updateexam', methods=['POST'])
def update_exam():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    exam = Exam.query.filter_by(id=data['id']).first()
    if not exam:
        return jsonify({'message': 'exam not found'})
    exam.exam_name = data['exam_name']
    exam.exam_description = data.get('exam_description')
    exam.exam_type = data['exam_type']
    exam.duration = int(data['duration'])
    exam.max_marks = int(data['max_marks'])
    exam.student_booking_start = datetime.fromisoformat(data['student_booking_start'])
    exam.student_booking_end = datetime.fromisoformat(data['student_booking_end'])
    exam.slot_create_start = datetime.fromisoformat(data['slot_create_start'])
    exam.slot_create_end = datetime.fromisoformat(data['slot_create_end'])
    exam.exam_start_date = datetime.fromisoformat(data['exam_start_date'])
    exam.exam_end_date = datetime.fromisoformat(data['exam_end_date'])
    exam.course_id = int(data['course_id'])
    if data.get('status'):
        exam.status = data['status']
    db.session.commit()
    cache.delete('exams_all')
    cache.delete('schedule_' + str(exam.id))
    cache.delete('rubrics_' + str(exam.id))
    return jsonify({'message': 'exam updated'})

@app.route('/deleteexam', methods=['POST'])
def delete_exam():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    exam = Exam.query.filter_by(id=data['id']).first()
    if not exam:
        return jsonify({'message': 'exam not found'})
    if len(exam.slots) > 0:
        return jsonify({'message': 'exam has slots'})
    for r in list(exam.rubrics):
        db.session.delete(r)
    db.session.delete(exam)
    db.session.commit()
    cache.delete('exams_all')
    cache.delete('rubrics_' + str(data['id']))
    return jsonify({'message': 'exam removed'})

@app.route('/exams', methods=['GET'])
def get_exams():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user:
        return jsonify({'message': 'not allowed'})
    cached = cache.get('exams_all')
    if cached:
        data = json.loads(cached)
    else:
        exams = Exam.query.all()
        data = []
        for e in exams:
            data.append({
                'id': e.id,
                'exam_name': e.exam_name,
                'exam_description': e.exam_description,
                'exam_type': e.exam_type,
                'duration': e.duration,
                'max_marks': e.max_marks,
                'student_booking_start': e.student_booking_start.isoformat(),
                'student_booking_end': e.student_booking_end.isoformat(),
                'slot_create_start': e.slot_create_start.isoformat(),
                'slot_create_end': e.slot_create_end.isoformat(),
                'exam_start_date': e.exam_start_date.isoformat(),
                'exam_end_date': e.exam_end_date.isoformat(),
                'status': e.status,
                'course_id': e.course_id,
                'course_name': e.course.course_name,
                'course_code': e.course.course_code
            })
        cache.setex('exams_all', 120, json.dumps(data))
    q = request.args.get('q', '')
    exam_type = request.args.get('exam_type', '')
    if q != '' or exam_type != '':
        filtered = []
        for e in data:
            ok = True
            if q != '':
                name_ok = q.lower() in e['exam_name'].lower()
                course_ok = q.lower() in e['course_name'].lower()
                if not name_ok and not course_ok:
                    ok = False
            if exam_type != '' and e['exam_type'] != exam_type:
                ok = False
            if ok:
                filtered.append(e)
        data = filtered
    return jsonify(data)

@app.route('/examstatus', methods=['POST'])
def exam_status():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    allowed = ['Draft', 'Slot Creation', 'Booking Open', 'Closed', 'Completed']
    if data['status'] not in allowed:
        return jsonify({'message': 'invalid status'})
    exam = Exam.query.filter_by(id=data['exam_id']).first()
    if not exam:
        return jsonify({'message': 'exam not found'})
    exam.status = data['status']
    db.session.commit()
    cache.delete('exams_all')
    cache.delete('schedule_' + str(exam.id))
    return jsonify({'message': 'status updated'})

@app.route('/publish', methods=['POST'])
def publish():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    exam = Exam.query.filter_by(id=data['exam_id']).first()
    if not exam:
        return jsonify({'message': 'exam not found'})
    count = 0
    for slot in exam.slots:
        for b in slot.bookings:
            if b.evaluation:
                b.evaluation.status = 'Published'
                count = count + 1
    db.session.commit()
    return jsonify({'message': 'results published', 'count': count})

@app.route('/completeexam', methods=['POST'])
def complete_exam():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'examiner':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    exam = Exam.query.filter_by(id=data['exam_id']).first()
    if not exam:
        return jsonify({'message': 'exam not found'})
    owns = False
    for s in user.slots:
        if s.exam_id == exam.id:
            owns = True
    if not owns:
        return jsonify({'message': 'not your exam'})
    exam.status = 'Completed'
    for s in exam.slots:
        if s.status != 'Cancelled':
            s.status = 'Completed'
    db.session.commit()
    cache.delete('exams_all')
    cache.delete('all_slots')
    cache.delete('schedule_' + str(exam.id))
    return jsonify({'message': 'examination marked completed'})

#--- rubrics ---
@app.route('/addrubric', methods=['POST'])
def add_rubric():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    rubric = Rubric(criterion_name=data['criterion_name'],
                    max_marks=int(data['max_marks']),
                    weightage=int(data['weightage']),
                    description=data.get('description'),
                    exam_id=int(data['exam_id']))
    db.session.add(rubric)
    db.session.commit()
    cache.delete('rubrics_' + str(rubric.exam_id))
    return jsonify({'message': 'rubric added', 'id': rubric.id})

@app.route('/updaterubric', methods=['POST'])
def update_rubric():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    rubric = Rubric.query.filter_by(id=data['id']).first()
    if not rubric:
        return jsonify({'message': 'rubric not found'})
    rubric.criterion_name = data['criterion_name']
    rubric.max_marks = int(data['max_marks'])
    rubric.weightage = int(data['weightage'])
    rubric.description = data.get('description')
    db.session.commit()
    cache.delete('rubrics_' + str(rubric.exam_id))
    return jsonify({'message': 'rubric updated'})

@app.route('/deleterubric', methods=['POST'])
def delete_rubric():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    rubric = Rubric.query.filter_by(id=data['id']).first()
    if not rubric:
        return jsonify({'message': 'rubric not found'})
    exam_id = rubric.exam_id
    db.session.delete(rubric)
    db.session.commit()
    cache.delete('rubrics_' + str(exam_id))
    return jsonify({'message': 'rubric removed'})

@app.route('/rubrics/<int:exam_id>', methods=['GET'])
def get_rubrics(exam_id):
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user:
        return jsonify({'message': 'not allowed'})
    key = 'rubrics_' + str(exam_id)
    cached = cache.get(key)
    if cached:
        return jsonify(json.loads(cached))
    exam = Exam.query.filter_by(id=exam_id).first()
    if not exam:
        return jsonify({'message': 'exam not found'})
    data = []
    for r in exam.rubrics:
        data.append({
            'id': r.id,
            'criterion_name': r.criterion_name,
            'max_marks': r.max_marks,
            'weightage': r.weightage,
            'description': r.description,
            'exam_id': r.exam_id
        })
    cache.setex(key, 120, json.dumps(data))
    return jsonify(data)

#--- examiners and students ---
@app.route('/addexaminer', methods=['POST'])
def add_examiner():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    old_user = User.query.filter_by(email=data['email']).first()
    if old_user:
        return jsonify({'message': 'User already exists'})
    new_user = User(name=data['name'], email=data['email'], password=data['password'], role='examiner', ph_no=data.get('ph_no'), dept=data.get('department'))
    db.session.add(new_user)
    db.session.commit()
    profile = ExaminerProfile(user_id=new_user.id, department=data['department'], specialization=data['specialization'], ph_no=data.get('ph_no'), achievements=data.get('achievements'))
    db.session.add(profile)
    db.session.commit()
    return jsonify({'message': 'examiner added', 'id': new_user.id})

@app.route('/updateexaminer', methods=['POST'])
def update_examiner():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    examiner = User.query.filter_by(id=data['id'], role='examiner').first()
    if not examiner:
        return jsonify({'message': 'examiner not found'})
    examiner.name = data['name']
    examiner.ph_no = data.get('ph_no')
    examiner.dept = data.get('department')
    if examiner.examiner_profile:
        examiner.examiner_profile.department = data['department']
        examiner.examiner_profile.specialization = data['specialization']
        examiner.examiner_profile.ph_no = data.get('ph_no')
        examiner.examiner_profile.achievements = data.get('achievements')
    db.session.commit()
    return jsonify({'message': 'examiner updated'})

@app.route('/deleteexaminer', methods=['POST'])
def delete_examiner():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    examiner = User.query.filter_by(id=data['id'], role='examiner').first()
    if not examiner:
        return jsonify({'message': 'examiner not found'})
    if len(examiner.slots) > 0:
        return jsonify({'message': 'examiner has slots'})
    if examiner.examiner_profile:
        db.session.delete(examiner.examiner_profile)
    db.session.delete(examiner)
    db.session.commit()
    return jsonify({'message': 'examiner removed'})

@app.route('/examiners', methods=['GET'])
def get_examiners():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    examiners = User.query.filter_by(role='examiner').all()
    data = []
    for ex in examiners:
        department = ''
        specialization = ''
        achievements = ''
        if ex.examiner_profile:
            department = ex.examiner_profile.department
            specialization = ex.examiner_profile.specialization
            achievements = ex.examiner_profile.achievements
        data.append({
            'id': ex.id,
            'name': ex.name,
            'email': ex.email,
            'ph_no': ex.ph_no,
            'department': department,
            'specialization': specialization,
            'achievements': achievements
        })
    return jsonify(data)

@app.route('/students', methods=['GET'])
def get_students():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    students = User.query.filter_by(role='student').all()
    data = []
    for s in students:
        department = s.dept
        session = ''
        if s.student_profile:
            department = s.student_profile.department
            session = s.student_profile.session
        data.append({
            'id': s.id,
            'name': s.name,
            'email': s.email,
            'ph_no': s.ph_no,
            'department': department,
            'session': session
        })
    return jsonify(data)

@app.route('/deletestudent', methods=['POST'])
def delete_student():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    student = User.query.filter_by(id=data['id'], role='student').first()
    if not student:
        return jsonify({'message': 'student not found'})
    if len(student.bookings) > 0:
        return jsonify({'message': 'student has bookings'})
    if student.student_profile:
        db.session.delete(student.student_profile)
    db.session.delete(student)
    db.session.commit()
    return jsonify({'message': 'student removed'})

@app.route('/profile', methods=['POST'])
def update_profile():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'student':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    user.name = data['name']
    user.ph_no = data.get('ph_no')
    user.dept = data.get('dept')
    if user.student_profile:
        user.student_profile.department = data.get('dept') or user.student_profile.department
        user.student_profile.ph_no = data.get('ph_no')
    db.session.commit()
    return jsonify({'message': 'profile updated'})

#--- slots ---
@app.route('/addslot', methods=['POST'])
def add_slot():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'examiner':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    exam = Exam.query.filter_by(id=data['exam_id']).first()
    if not exam:
        return jsonify({'message': 'exam not found'})
    now = datetime.now()
    if exam.status != 'Slot Creation':
        return jsonify({'message': 'slot creation is not open'})
    if now < exam.slot_create_start or now > exam.slot_create_end:
        return jsonify({'message': 'outside slot creation period'})
    seats = int(data['max_students'])
    if seats < 1:
        return jsonify({'message': 'capacity must be at least 1'})
    slot = Slot(exam_id=exam.id,
                examiner_id=user.id,
                slot_date=date.fromisoformat(data['slot_date']),
                start_time=data['start_time'],
                end_time=data['end_time'],
                max_students=seats,
                available_seats=seats,
                status='Available',
                meeting_link=data.get('meeting_link'))
    db.session.add(slot)
    db.session.commit()
    cache.delete('exams_all')
    cache.delete('all_slots')
    cache.delete('schedule_' + str(exam.id))
    return jsonify({'message': 'slot created', 'id': slot.id})

@app.route('/updateslot', methods=['POST'])
def update_slot():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'examiner':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    slot = Slot.query.filter_by(id=data['id']).first()
    if not slot:
        return jsonify({'message': 'slot not found'})
    if slot.examiner_id != user.id:
        return jsonify({'message': 'not your slot'})
    now = datetime.now()
    if now >= slot.exam.student_booking_start:
        return jsonify({'message': 'booking already started'})
    booked = 0
    for b in slot.bookings:
        if b.status != 'Cancelled':
            booked = booked + 1
    seats = int(data['max_students'])
    if seats < booked:
        return jsonify({'message': 'capacity below booked students'})
    slot.slot_date = date.fromisoformat(data['slot_date'])
    slot.start_time = data['start_time']
    slot.end_time = data['end_time']
    slot.max_students = seats
    slot.available_seats = seats - booked
    slot.meeting_link = data.get('meeting_link')
    if slot.available_seats == 0:
        slot.status = 'Full'
    else:
        slot.status = 'Available'
    db.session.commit()
    cache.delete('all_slots')
    cache.delete('schedule_' + str(slot.exam_id))
    return jsonify({'message': 'slot updated'})

@app.route('/deleteslot', methods=['POST'])
def delete_slot():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'examiner':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    slot = Slot.query.filter_by(id=data['id']).first()
    if not slot:
        return jsonify({'message': 'slot not found'})
    if slot.examiner_id != user.id:
        return jsonify({'message': 'not your slot'})
    now = datetime.now()
    if now >= slot.exam.student_booking_start:
        return jsonify({'message': 'booking already started'})
    for b in slot.bookings:
        if b.status != 'Cancelled':
            return jsonify({'message': 'slot has bookings'})
    exam_id = slot.exam_id
    db.session.delete(slot)
    db.session.commit()
    cache.delete('all_slots')
    cache.delete('schedule_' + str(exam_id))
    return jsonify({'message': 'slot removed'})

@app.route('/schedule/<int:exam_id>', methods=['GET'])
def get_schedule(exam_id):
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user:
        return jsonify({'message': 'not allowed'})
    key = 'schedule_' + str(exam_id)
    cached = cache.get(key)
    if cached:
        return jsonify(json.loads(cached))
    exam = Exam.query.filter_by(id=exam_id).first()
    if not exam:
        return jsonify({'message': 'exam not found'})
    data = []
    for s in exam.slots:
        data.append({
            'id': s.id,
            'exam_id': s.exam_id,
            'exam_name': s.exam.exam_name,
            'examiner_id': s.examiner_id,
            'examiner_name': s.examiner.name,
            'slot_date': str(s.slot_date),
            'start_time': s.start_time,
            'end_time': s.end_time,
            'max_students': s.max_students,
            'available_seats': s.available_seats,
            'status': s.status,
            'meeting_link': s.meeting_link
        })
    cache.setex(key, 120, json.dumps(data))
    return jsonify(data)

@app.route('/allslots', methods=['GET'])
def all_slots():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    cached = cache.get('all_slots')
    if cached:
        return jsonify(json.loads(cached))
    slots = Slot.query.all()
    data = []
    for s in slots:
        data.append({
            'id': s.id,
            'exam_id': s.exam_id,
            'exam_name': s.exam.exam_name,
            'examiner_name': s.examiner.name,
            'slot_date': str(s.slot_date),
            'start_time': s.start_time,
            'end_time': s.end_time,
            'max_students': s.max_students,
            'available_seats': s.available_seats,
            'status': s.status,
            'meeting_link': s.meeting_link
        })
    cache.setex('all_slots', 120, json.dumps(data))
    return jsonify(data)

#--- bookings ---
@app.route('/book', methods=['POST'])
def book():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'student':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    slot = Slot.query.filter_by(id=data['slot_id']).first()
    if not slot:
        return jsonify({'message': 'slot not found'})
    exam = slot.exam
    now = datetime.now()
    if exam.status != 'Booking Open':
        return jsonify({'message': 'booking is not open'})
    if now < exam.student_booking_start or now > exam.student_booking_end:
        return jsonify({'message': 'outside booking period'})
    if slot.status != 'Available' or slot.available_seats < 1:
        return jsonify({'message': 'slot is full'})
    for b in user.bookings:
        if b.status != 'Cancelled' and b.slot.exam_id == exam.id:
            return jsonify({'message': 'already booked for this exam'})
    booking = Booking(student_id=user.id, slot_id=slot.id, booking_date=datetime.now(), status='Booked')
    slot.available_seats = slot.available_seats - 1
    if slot.available_seats == 0:
        slot.status = 'Full'
    db.session.add(booking)
    db.session.commit()
    cache.delete('all_slots')
    cache.delete('schedule_' + str(exam.id))
    return jsonify({'message': 'slot booked', 'id': booking.id})

@app.route('/cancelbooking', methods=['POST'])
def cancel_booking():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'student':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    booking = Booking.query.filter_by(id=data['booking_id']).first()
    if not booking or booking.student_id != user.id:
        return jsonify({'message': 'booking not found'})
    if booking.status != 'Booked':
        return jsonify({'message': 'booking cannot be cancelled'})
    exam = booking.slot.exam
    now = datetime.now()
    if exam.status in ['Closed', 'Completed'] or now > exam.student_booking_end:
        return jsonify({'message': 'booking deadline has passed'})
    booking.status = 'Cancelled'
    slot = booking.slot
    if slot.available_seats < slot.max_students:
        slot.available_seats = slot.available_seats + 1
    if slot.status == 'Full':
        slot.status = 'Available'
    db.session.commit()
    cache.delete('all_slots')
    cache.delete('schedule_' + str(exam.id))
    return jsonify({'message': 'booking cancelled'})

@app.route('/reschedule', methods=['POST'])
def reschedule():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    booking = Booking.query.filter_by(id=data['booking_id']).first()
    if not booking:
        return jsonify({'message': 'booking not found'})
    if booking.status == 'Cancelled':
        return jsonify({'message': 'booking is cancelled'})
    new_slot = Slot.query.filter_by(id=data['slot_id']).first()
    if not new_slot:
        return jsonify({'message': 'slot not found'})
    old_slot = booking.slot
    if new_slot.exam_id != old_slot.exam_id:
        return jsonify({'message': 'slot is for a different exam'})
    if new_slot.id == old_slot.id:
        return jsonify({'message': 'same slot'})
    if new_slot.available_seats < 1 or new_slot.status == 'Cancelled':
        return jsonify({'message': 'new slot has no seats'})
    if old_slot.available_seats < old_slot.max_students:
        old_slot.available_seats = old_slot.available_seats + 1
    if old_slot.status == 'Full':
        old_slot.status = 'Available'
    new_slot.available_seats = new_slot.available_seats - 1
    if new_slot.available_seats == 0:
        new_slot.status = 'Full'
    booking.slot_id = new_slot.id
    db.session.commit()
    cache.delete('all_slots')
    cache.delete('schedule_' + str(old_slot.exam_id))
    return jsonify({'message': 'booking moved'})

@app.route('/bookings', methods=['GET'])
def get_bookings():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    bookings = Booking.query.all()
    data = []
    for b in bookings:
        marks = ''
        if b.evaluation:
            marks = b.evaluation.total_marks
        data.append({
            'id': b.id,
            'student_id': b.student_id,
            'student_name': b.student.name,
            'slot_id': b.slot_id,
            'exam_name': b.slot.exam.exam_name,
            'exam_id': b.slot.exam_id,
            'slot_date': str(b.slot.slot_date),
            'start_time': b.slot.start_time,
            'examiner_name': b.slot.examiner.name,
            'status': b.status,
            'booking_date': b.booking_date.isoformat(),
            'marks': marks
        })
    return jsonify(data)

@app.route('/evaluate', methods=['POST'])
def evaluate():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'examiner':
        return jsonify({'message': 'not allowed'})
    data = request.get_json()
    booking = Booking.query.filter_by(id=data['booking_id']).first()
    if not booking:
        return jsonify({'message': 'booking not found'})
    if booking.slot.examiner_id != user.id:
        return jsonify({'message': 'not your student'})
    if booking.status == 'Cancelled':
        return jsonify({'message': 'booking is cancelled'})
    marks = int(data['total_marks'])
    if marks < 0 or marks > booking.slot.exam.max_marks:
        return jsonify({'message': 'marks out of range'})
    if booking.evaluation:
        if booking.evaluation.status == 'Published':
            return jsonify({'message': 'already published'})
        booking.evaluation.total_marks = marks
        booking.evaluation.remarks = data.get('remarks')
        booking.evaluation.evaluation_date = datetime.now()
        db.session.commit()
        return jsonify({'message': 'evaluation updated'})
    evaluation = Evaluation(booking_id=booking.id,
                            student_id=booking.student_id,
                            examiner_id=user.id,
                            total_marks=marks,
                            remarks=data.get('remarks'),
                            evaluation_date=datetime.now(),
                            status='Submitted')
    booking.status = 'Completed'
    db.session.add(evaluation)
    db.session.commit()
    return jsonify({'message': 'evaluation submitted'})

#--- dashboards, search, reports ---
@app.route('/admin/dashboard', methods=['GET'])
def admin_dashboard():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    return jsonify({
        'courses': Course.query.count(),
        'exams': Exam.query.count(),
        'students': User.query.filter_by(role='student').count(),
        'examiners': User.query.filter_by(role='examiner').count(),
        'slots': Slot.query.count(),
        'bookings': Booking.query.count()
    })

@app.route('/examiner/dashboard', methods=['GET'])
def examiner_dashboard():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'examiner':
        return jsonify({'message': 'not allowed'})
    assigned = []
    seen = []
    for s in user.slots:
        if s.exam_id not in seen:
            seen.append(s.exam_id)
            assigned.append({
                'id': s.exam.id,
                'exam_name': s.exam.exam_name,
                'exam_type': s.exam.exam_type,
                'status': s.exam.status,
                'course_name': s.exam.course.course_name,
                'has_slot': True
            })
    exams = Exam.query.all()
    for e in exams:
        if e.status == 'Slot Creation' and e.id not in seen:
            seen.append(e.id)
            assigned.append({
                'id': e.id,
                'exam_name': e.exam_name,
                'exam_type': e.exam_type,
                'status': e.status,
                'course_name': e.course.course_name,
                'has_slot': False
            })
    slot_rows = []
    booked_students = 0
    pending = 0
    booking_rows = []
    for s in user.slots:
        slot_rows.append({
            'id': s.id,
            'exam_id': s.exam_id,
            'exam_name': s.exam.exam_name,
            'slot_date': str(s.slot_date),
            'start_time': s.start_time,
            'end_time': s.end_time,
            'max_students': s.max_students,
            'available_seats': s.available_seats,
            'status': s.status,
            'meeting_link': s.meeting_link
        })
        for b in s.bookings:
            if b.status == 'Cancelled':
                continue
            booked_students = booked_students + 1
            if b.status == 'Booked' and b.evaluation is None:
                pending = pending + 1
            marks = ''
            remarks = ''
            ev_status = ''
            if b.evaluation:
                marks = b.evaluation.total_marks
                remarks = b.evaluation.remarks
                ev_status = b.evaluation.status
            booking_rows.append({
                'booking_id': b.id,
                'student_name': b.student.name,
                'exam_id': s.exam_id,
                'exam_name': s.exam.exam_name,
                'slot_date': str(s.slot_date),
                'start_time': s.start_time,
                'status': b.status,
                'marks': marks,
                'remarks': remarks,
                'evaluation_status': ev_status
            })
    return jsonify({
        'assigned_exams': assigned,
        'slots': slot_rows,
        'slot_count': len(slot_rows),
        'booked_students': booked_students,
        'pending_evaluations': pending,
        'bookings': booking_rows
    })

@app.route('/student/dashboard', methods=['GET'])
def student_dashboard():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'student':
        return jsonify({'message': 'not allowed'})
    booked = []
    upcoming = []
    results = []
    for b in user.bookings:
        item = {
            'booking_id': b.id,
            'status': b.status,
            'exam_name': b.slot.exam.exam_name,
            'exam_status': b.slot.exam.status,
            'course': b.slot.exam.course.course_name,
            'date': str(b.slot.slot_date),
            'start_time': b.slot.start_time,
            'end_time': b.slot.end_time,
            'examiner': b.slot.examiner.name,
            'meeting_link': b.slot.meeting_link
        }
        booked.append(item)
        if b.status == 'Booked':
            upcoming.append(item)
        if b.evaluation and b.evaluation.status == 'Published':
            results.append({
                'exam_name': b.slot.exam.exam_name,
                'course': b.slot.exam.course.course_name,
                'marks': b.evaluation.total_marks,
                'remarks': b.evaluation.remarks,
                'examiner': b.slot.examiner.name,
                'date': str(b.slot.slot_date)
            })
    open_exams = 0
    open_slots = 0
    exams = Exam.query.filter_by(status='Booking Open').all()
    for e in exams:
        open_exams = open_exams + 1
        for s in e.slots:
            if s.status == 'Available' and s.available_seats > 0:
                open_slots = open_slots + 1
    dept = user.dept
    if user.student_profile:
        dept = user.student_profile.department
    return jsonify({
        'name': user.name,
        'email': user.email,
        'ph_no': user.ph_no,
        'dept': dept,
        'available_exams': open_exams,
        'available_slots': open_slots,
        'upcoming': upcoming,
        'booked': booked,
        'results': results
    })

@app.route('/search', methods=['GET'])
def search():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    q = request.args.get('q', '').lower()
    students = []
    examiners = []
    exams = []
    bookings = []
    for s in User.query.filter_by(role='student').all():
        if q in s.name.lower() or q in s.email.lower():
            students.append({'id': s.id, 'name': s.name, 'email': s.email})
    for ex in User.query.filter_by(role='examiner').all():
        if q in ex.name.lower() or q in ex.email.lower():
            examiners.append({'id': ex.id, 'name': ex.name, 'email': ex.email})
    for e in Exam.query.all():
        if q in e.exam_name.lower() or q in e.course.course_name.lower():
            exams.append({'id': e.id, 'exam_name': e.exam_name, 'status': e.status, 'course_name': e.course.course_name})
    for b in Booking.query.all():
        if q in b.student.name.lower() or q in b.slot.exam.exam_name.lower() or q in b.status.lower():
            bookings.append({'id': b.id, 'student_name': b.student.name, 'exam_name': b.slot.exam.exam_name, 'status': b.status})
    return jsonify({'students': students, 'examiners': examiners, 'exams': exams, 'bookings': bookings})

@app.route('/reports', methods=['GET'])
def reports():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'admin':
        return jsonify({'message': 'not allowed'})
    conducted = 0
    for e in Exam.query.all():
        if e.status == 'Completed':
            conducted = conducted + 1
    completed_bookings = 0
    pending = 0
    for b in Booking.query.all():
        if b.status == 'Completed':
            completed_bookings = completed_bookings + 1
        if b.status == 'Booked' and b.evaluation is None:
            pending = pending + 1
    active = []
    top_name = 'None'
    top_count = 0
    for ex in User.query.filter_by(role='examiner').all():
        count = len(ex.examiner_evaluations)
        active.append({'name': ex.name, 'evaluations': count})
        if count > top_count:
            top_count = count
            top_name = ex.name
    return jsonify({
        'examinations_conducted': conducted,
        'students_evaluated': Evaluation.query.count(),
        'completed_bookings': completed_bookings,
        'pending_evaluations': pending,
        'most_active_examiner': top_name,
        'examiners': active
    })

@app.route('/export', methods=['POST'])
def export_csv():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'student':
        return jsonify({'message': 'not allowed'})
    export_history.delay(user.id)
    return jsonify({'message': 'export started. you will get an alert when it is ready'})

@app.route('/download_export', methods=['GET'])
def download_export():
    auth = request.headers.get('Authorization', '')
    token = auth.replace('Bearer ', '')
    data_token = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
    user = User.query.filter_by(id=data_token['id']).first()
    if not user or user.role != 'student':
        return jsonify({'message': 'not allowed'})
    path = os.path.join(app.instance_path, 'exports', 'student_' + str(user.id) + '.csv')
    return send_file(path, as_attachment=True, download_name='examination_history.csv')


@celery.task(name='daily_reminder')
def daily_reminder():
    with app.app_context():
        today = date.today()
        tomorrow = today + timedelta(days=1)
        bookings = Booking.query.all()
        for b in bookings:
            if b.status != 'Booked':
                continue
            if b.slot.slot_date != today and b.slot.slot_date != tomorrow:
                continue
            body = '<p>Examination: ' + b.slot.exam.exam_name + '</p>'
            body = body + '<p>Date and time: ' + str(b.slot.slot_date) + ' ' + b.slot.start_time + ' - ' + b.slot.end_time + '</p>'
            body = body + '<p>Examiner: ' + b.slot.examiner.name + '</p>'
            desc = b.slot.exam.exam_description
            if not desc:
                desc = ''
            body = body + '<p>Instructions: ' + desc + '</p>'
            msg = MIMEText(body, 'html')
            msg['Subject'] = 'Daily Examination Reminder'
            msg['From'] = 'emp@localhost'
            msg['To'] = b.student.email
            if SMTP_USER != '':
                server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
                server.starttls()
                server.login(SMTP_USER, SMTP_PASS)
                server.send_message(msg)
                server.quit()
            else:
                folder = os.path.join(app.instance_path, 'mails')
                os.makedirs(folder, exist_ok=True)
                f = open(os.path.join(folder, 'reminder_' + str(b.id) + '.html'), 'w')
                f.write(body)
                f.close()


@celery.task(name='monthly_report')
def monthly_report():
    with app.app_context():
        conducted = 0
        for e in Exam.query.all():
            if e.status == 'Completed':
                conducted = conducted + 1
        completed_bookings = 0
        pending = 0
        for b in Booking.query.all():
            if b.status == 'Completed':
                completed_bookings = completed_bookings + 1
            if b.status == 'Booked' and b.evaluation is None:
                pending = pending + 1
        evaluated = Evaluation.query.count()
        top_name = 'None'
        top_count = 0
        rows = ''
        for ex in User.query.filter_by(role='examiner').all():
            count = len(ex.examiner_evaluations)
            rows = rows + '<li>' + ex.name + ': ' + str(count) + ' evaluations</li>'
            if count > top_count:
                top_count = count
                top_name = ex.name
        body = '<h2>Monthly Examination Report</h2>'
        body = body + '<p>Examinations conducted: ' + str(conducted) + '</p>'
        body = body + '<p>Students evaluated: ' + str(evaluated) + '</p>'
        body = body + '<p>Completed bookings: ' + str(completed_bookings) + '</p>'
        body = body + '<p>Pending evaluations: ' + str(pending) + '</p>'
        body = body + '<p>Most active examiner: ' + top_name + ' (' + str(top_count) + ')</p>'
        body = body + '<ul>' + rows + '</ul>'
        admin = User.query.filter_by(role='admin').first()
        msg = MIMEText(body, 'html')
        msg['Subject'] = 'Monthly Examination Report'
        msg['From'] = 'emp@localhost'
        msg['To'] = admin.email
        if SMTP_USER != '':
            server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
            server.quit()
        else:
            folder = os.path.join(app.instance_path, 'mails')
            os.makedirs(folder, exist_ok=True)
            f = open(os.path.join(folder, 'monthly_report.html'), 'w')
            f.write(body)
            f.close()


@celery.task(name='export_history')
def export_history(student_id):
    with app.app_context():
        student = User.query.filter_by(id=student_id).first()
        lines = ['Student ID,Examination Name,Course,Examination Date,Examiner,Marks Obtained,Booking Status']
        for b in student.bookings:
            exam_name = b.slot.exam.exam_name.replace(',', ' ')
            course_name = b.slot.exam.course.course_name.replace(',', ' ')
            examiner_name = b.slot.examiner.name.replace(',', ' ')
            marks = ''
            if b.evaluation:
                marks = str(b.evaluation.total_marks)
            line = str(student.id) + ',' + exam_name + ',' + course_name + ',' + str(b.slot.slot_date) + ',' + examiner_name + ',' + marks + ',' + b.status
            lines.append(line)
        folder = os.path.join(app.instance_path, 'exports')
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, 'student_' + str(student.id) + '.csv')
        f = open(path, 'w')
        f.write('\n'.join(lines))
        f.close()
        body = '<p>Your examination history CSV is ready.</p><p>File: ' + path + '</p>'
        msg = MIMEText(body, 'html')
        msg['Subject'] = 'Examination history export is ready'
        msg['From'] = 'emp@localhost'
        msg['To'] = student.email
        if SMTP_USER != '':
            server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
            server.quit()
        else:
            mail_folder = os.path.join(app.instance_path, 'mails')
            os.makedirs(mail_folder, exist_ok=True)
            mf = open(os.path.join(mail_folder, 'export_' + str(student.id) + '.html'), 'w')
            mf.write(body)
            mf.close()


with app.app_context():
    db.create_all()
    admin = User.query.filter_by(email='admin@example.com').first()
    if not admin:
        admin = User(name='Admin', role='admin', email='admin@example.com', password='123', ph_no='1234567890', dept='Admin')
        db.session.add(admin)
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True)
