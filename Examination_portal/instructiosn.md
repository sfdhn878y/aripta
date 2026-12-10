# MAD 2 Project – Instructions (EMP-V2)

These instructions explain how to work on my MAD 2 (Modern Application Development 2) project, the **Examination Management Portal – V2 (EMP-V2)**: what has to be built, how to review it, what to report back, and the rules every code change must follow.

Stack used in the project: **Flask** (API), **VueJS** (UI), **SQLite + Flask-SQLAlchemy** (database), **Redis** (caching), **Redis + Celery** (batch jobs) and **JWT** (authentication). Always follow whatever is actually used in my project.

---

## 1. Inputs

| # | Input | What it is |
|---|-------|------------|
| 1 | **My project** | The code to review and complete |
| 2 | **Project statement** | The official list of requirements – included in Section 2 below |
| 3 | **Reference project** | A finished project, used only for comparison |

**Waiting rule:** Do not start the work or reply while I am still sending files or instructions. Start only after I say **"complete"**.

---

## 2. Project requirements – Examination Management Portal V2

### 2.1 Overview

Institutions manage exams through spreadsheets, emails and manual coordination, which makes schedules, examiner availability, slot booking, rubrics and result publishing hard to handle. EMP-V2 is a web app where **Admin**, **Examiners** and **Students** each work on the exam process according to their role.

### 2.2 Mandatory frameworks

| Purpose | Framework |
|---------|-----------|
| API | Flask |
| UI | VueJS (Vue CLI only if required – not necessary) |
| Entry point | Jinja2 template, only as the entry point when Vue is used through CDN (never for UI) |
| Styling | Bootstrap is listed as the only allowed CSS framework – **this project uses plain internal CSS instead (see Section 4.5)** |
| Database | SQLite only |
| Caching | Redis |
| Batch jobs | Redis + Celery |

Rules from the statement:

- All demos must run on the local machine.
- No other framework/library is allowed apart from the ones above.
- The database must be created programmatically (model code / table creation). Manual creation with a tool like DB Browser for SQLite is **not allowed**.

### 2.3 Models and attributes

The statement says these tables and fields are not exhaustive – tables and fields can be added or removed as needed (ask me first – see Step 5).

**User** – one unified model for all roles (Admin / Examiner / Student), with a role field.

**Course**

| Attribute |
|-----------|
| Course ID |
| Course Code |
| Course Name |
| Description |
| Status |
| Extra fields if needed |

**Examination** – created by Admin for a course.

| Attribute |
|-----------|
| Exam ID |
| Course ID |
| Examination Name |
| Examination Type (Viva / Practical / Project Demo / Assessment) |
| Duration |
| Maximum Marks |
| Slot Creation Start Date |
| Slot Creation End Date |
| Slot Booking Start Date |
| Slot Booking End Date |
| Examination Status (Draft / Slot Creation / Booking Open / Closed / Completed) |
| Extra fields if needed |

**Examination Rubric** – evaluation criteria examiners use.

| Attribute |
|-----------|
| Rubric ID |
| Examination ID |
| Criterion Name |
| Maximum Marks |
| Weightage |
| Description |
| Extra fields if needed |

**Examination Slot** – a time slot an examiner creates for an exam.

| Attribute |
|-----------|
| Slot ID |
| Examination ID |
| Examiner ID |
| Date |
| Start Time |
| End Time |
| Maximum Student Capacity |
| Available Seats |
| Status (Available / Full / Cancelled / Completed) |
| Meeting Link (optional) |
| Extra fields if needed |

**Booking** – a student's booking of a slot.

| Attribute |
|-----------|
| Booking ID |
| Student ID |
| Slot ID |
| Booking Date |
| Status (Booked / Cancelled / Completed) |
| Extra fields if needed |

**Evaluation** – a student's exam evaluation.

| Attribute |
|-----------|
| Evaluation ID |
| Booking ID |
| Student ID |
| Examiner ID |
| Total Marks |
| Remarks |
| Evaluation Date |
| Status |
| Extra fields if needed |

**Examiner Profile** – details of an examiner.

| Attribute |
|-----------|
| Examiner ID |
| Name |
| Contact Details |
| Department |
| Status |
| Extra fields if needed |

Relationships (all with `backref` – see Section 4.2):

- [ ] Course → Examinations
- [ ] Examination → Rubrics
- [ ] Examination → Slots
- [ ] Examiner (User) → Slots
- [ ] Slot → Bookings
- [ ] Student (User) → Bookings
- [ ] Booking → Evaluation
- [ ] User → Examiner Profile

### 2.4 Authentication

- [ ] Students: register + login
- [ ] Admin and Examiners: login only (no registration)
- [ ] Exactly **one Admin**, created programmatically after the database is created
- [ ] Role-based access control with JWT tokens (the statement allows Flask-Security or JWT – my project uses JWT, so follow my project)
- [ ] One unified User model that tells the roles apart

### 2.5 Admin

Dashboard shows:

- [ ] Total number of courses
- [ ] Total number of examinations
- [ ] Total number of students and examiners
- [ ] Total number of examination slots
- [ ] Total number of bookings

Admin can:

- [ ] Create, update and remove courses
- [ ] Create, update and manage examinations
- [ ] Create and manage examination rubrics
- [ ] Add and manage examiners
- [ ] Configure examination timelines (slot creation and booking dates)
- [ ] Open and close examiner slot creation
- [ ] Open and close student slot booking
- [ ] View all examiner slots
- [ ] View all bookings
- [ ] Reschedule examination slots/bookings when required
- [ ] Change the assigned examiner / reassign students to another examiner in exceptional situations
- [ ] View and manage all students, examiners and examinations
- [ ] Search students, examiners, examinations and bookings
- [ ] Publish examination results
- [ ] View examination reports and statistics
- [ ] View all historical examination data

### 2.6 Examiner

- [ ] Can log in only after being created by Admin

Dashboard shows:

- [ ] Assigned examinations
- [ ] Created examination slots
- [ ] Number of booked students
- [ ] Pending evaluations

Examiner can:

- [ ] View assigned examinations
- [ ] Create examination slots (only during the slot creation period)
- [ ] Update or remove slots before student booking begins
- [ ] View students booked into their slots
- [ ] Evaluate students using the predefined rubric (only students booked into their own slots)
- [ ] Submit marks and remarks
- [ ] Update examination status / mark examination as completed

### 2.7 Student

- [ ] Self-register and log in

Dashboard shows:

- [ ] Available examinations
- [ ] Available slots
- [ ] Upcoming examinations
- [ ] Booked examination slots
- [ ] Published results

Student can:

- [ ] Edit/update profile
- [ ] View available examinations
- [ ] Search and filter examinations
- [ ] Book available examination slots (only during the booking period)
- [ ] View booking status
- [ ] Cancel bookings before the booking deadline
- [ ] View booking and examination history
- [ ] View examination status
- [ ] View published results, evaluation remarks and examiner feedback
- [ ] Export examination history as CSV (see 2.9 c)

### 2.8 Booking and evaluation rules

- [ ] Examiners can create slots only during the slot creation period
- [ ] Students can book only during the booking period
- [ ] A student can book only one slot per examination (no duplicate bookings)
- [ ] No overbooking beyond slot capacity
- [ ] Slot is automatically marked **Full** when capacity is reached
- [ ] Examiners can evaluate only students booked into their slots
- [ ] Admin can reschedule bookings and change the assigned examiner when required
- [ ] Complete examination and evaluation history is kept

### 2.9 Backend jobs (Celery + Redis)

**a. Scheduled job – daily examination reminder**

- [ ] Sends daily reminders to students through Google Chat webhook, SMS or Email (pick one)
- [ ] Reminder contains: examination name, date and time, assigned examiner, examination instructions
- [ ] Runs daily at a chosen time (Celery Beat)

**b. Scheduled job – monthly examination report**

- [ ] HTML report for Admin, sent by email (HTML or PDF)
- [ ] Generated on the first day of every month
- [ ] Includes: number of examinations conducted, number of students evaluated, number of completed bookings, pending evaluations, most active examiners

**c. User-triggered async job – export examination history as CSV**

- [ ] Triggered by the student from the student dashboard
- [ ] CSV columns: Student ID, Examination Name, Course, Examination Date, Examiner, Marks Obtained, Booking Status
- [ ] Runs as a batch job and sends an alert when complete

For "pick one" items, use the option my project already uses. If none is used yet, use the simplest one.

### 2.10 Performance and caching (Redis)

- [ ] Cache frequently accessed examinations
- [ ] Cache examination schedules
- [ ] Cache examination rubrics
- [ ] Cache expiry set
- [ ] API response times optimised

### 2.11 Notes on the project statement

- **Bootstrap:** the statement lists Bootstrap as the styling framework and allows no other CSS framework. I have chosen plain internal CSS instead (not a framework). Confirm with the course if unsure.
- **No new libraries:** the statement does not allow libraries outside the list, so do not add new packages beyond what my project already uses.
- **Database creation:** must be done in code with `db.create_all()` – this matches the no-migrations rule in Section 4.2.
- **Assigned examinations:** examiners see "assigned examinations", but the attribute lists have no examiner–examination link (only Slot has Examiner ID). Decide the simplest way to store this in Step 5.
- **Publishing results:** Admin publishes results, but no attribute stores this. A simple column (for example a results-published flag on Examination) is enough.
- **Open/close slot creation and booking:** can be done by changing Examination Status (Slot Creation / Booking Open / Closed) – no extra columns needed. The start/end dates are the timeline and the cancel deadline.
- **Reschedule / change examiner:** the simplest way is letting Admin move a booking to a different slot – this covers both rescheduling and changing the examiner.
- **Wireframe:** the statement refers to `Mad2-examination-wireframe.png` for app flow only. Exact UI replication is not mandatory.

---

## 3. Workflow

Follow these steps in order. Do not skip ahead to writing code.

### Step 1 – Read and understand my project

Read every file in my project before doing anything else. Understand and note:

- Folder and file structure
- How routes/APIs are written (blueprints or not, URL naming, how JSON is returned)
- Model names, columns and relationships
- Naming style (snake_case / camelCase), indentation, comments, quotes
- How JWT login and protected routes are done
- How Celery tasks, Celery Beat and Redis (cache + broker) are set up and used
- How Vue components are written (Options API or Composition API, CDN or CLI, `fetch` or `axios`)
- How CSS is written

Do **not** change anything in this step.

### Step 2 – Go through the requirements

Use Section 2. Every checkbox is one requirement to check.

### Step 3 – Read the reference project

For each requirement, check how the reference project implemented it. The reference project is for **understanding only** – do not copy its coding style. My style always wins.

### Step 4 – Compare and report what is missing

Before writing any code, report back to me in this format:

| Section | Requirement | Status | What is missing |
|---------|-------------|--------|-----------------|
| 2.7 Student | Cancel booking before deadline | Done / Partial / Missing | Short note |

After the table, give a short list of all **Missing** and **Partial** items. Wait for my reply before continuing.

### Step 5 – Ask me about models

Before any code changes, ask me two things:

1. **Rename models?** Suggest model names that could be clearer:
   | Current name | Suggested name | Why |
    |--------------|----------------|-----|

    Rename **only if I say yes**. If renamed, update every place it is used (routes, relationships, backrefs, Celery tasks, frontend fields).
2. **Optional models?** Suggest any extra models or columns that could be useful (for example for the open points in Section 2.11). Mark them as optional, keep them minimal, and add **only the ones I approve**.

Keep complexity low in both cases.

### Step 6 – Complete the missing parts

Write all missing and partial items in **the same coding and writing style as my project**, following every rule in Section 4.

### Step 7 – Tell me what changed

After finishing, give me a short list of the files changed and what was added in each.

---

## 4. Coding rules

### 4.1 General

- Match my existing coding and writing style exactly.
- Code must look human-written: simple, plain and easy to read.
- Nothing high-tech or unnecessary.
- Write simple functions. Each function does one clear job.
- Do not add new libraries beyond what my project already uses.

### 4.2 Database

- **No migrations.** Do not use Flask-Migrate or Alembic.
- To add or change a column:
  1. Edit the model.
  2. Delete the SQLite database file (for example inside `instance/`).
  3. Recreate the database with `db.create_all()`.
- The single Admin user must be created automatically after the database is created, so a fresh database works straight away.
- **Use** `backref` **to access related data. Do not use joins.**

Example (illustration only – match the names and style in my project):

```python
class Slot(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    exam_id = db.Column(db.Integer, db.ForeignKey('exam.id'))
    examiner_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    exam = db.relationship('Exam', backref='slots')
    examiner = db.relationship('User', backref='slots')


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    slot_id = db.Column(db.Integer, db.ForeignKey('slot.id'))
    student = db.relationship('User', backref='bookings')
    slot = db.relationship('Slot', backref='bookings')
```

Use it like this:

```python
student.bookings            # all bookings of a student
slot.bookings               # all students booked into a slot
booking.slot.exam.name      # exam name of a booking
booking.slot.examiner.name  # examiner of a booking
```

Do **not** write:

```python
db.session.query(Booking).join(Slot).filter(Slot.examiner_id == examiner_id).all()
```

### 4.3 Backend (Flask)

- **No helper functions.** Write the logic directly inside the route or task.
- **No** `try` **/** `except` **blocks** – not even ones that would normally be needed.
- **No extra error-handling code**, custom error classes, custom error messages or validation layers.
- Keep each route simple and straightforward.

### 4.4 Celery, Redis and JWT

- Write them **exactly the way they are written in my project**.
- Do not add anything new on top, such as:
  - Celery retries, extra config or advanced scheduling
  - New Redis uses beyond what the project needs (caching from Section 2.10 and the Celery broker)
  - JWT refresh tokens, token blacklists or custom decorators
- Only use something from this list if my project already uses it.

### 4.5 Frontend (VueJS)

- **No Bootstrap** or any other CSS framework or CDN stylesheet.
- Use **vanilla CSS written internally** in a `<style>` block inside the Vue component or HTML page.
- Use the same Vue style as my project (Options API or Composition API).
- Use simple methods. **Do not write functions nested inside other functions.**
- Use plain Vue features: `v-if`, `v-for`, `v-model`, `@click`, and `fetch` (or whatever my project uses).

Good (illustration only):

```js
methods: {
    async getBookings() {
        const res = await fetch('/api/bookings', {
            headers: { Authorization: 'Bearer ' + localStorage.getItem('token') }
        })
        this.bookings = await res.json()
    }
}
```

Do **not** write:

```js
methods: {
    loadExams() {
        const formatExam = (exam) => { /* ... */ }   // nested function – not allowed
        this.exams = this.raw.map(formatExam)
    }
}
```

If my project uses `.then()` instead of `async/await`, follow my project.

### 4.6 When I say "modify frontend"

"Modify frontend" means **change the look only**:

- Change CSS and layout only. Do not change any logic or functionality.
- Keep it minimal and clean.
- **No responsiveness** (no media queries).
- **No animations**, transitions or hover effects.

---

## 5. Quick Do / Don't

| Do | Don't |
|----|-------|
| Follow my coding style | Copy the reference project's style |
| Use `backref` | Use joins |
| Drop and recreate the database | Create migrations |
| Write logic inside the route | Write helper functions |
| Keep code plain, without error handling | Add `try` / `except` or error-handling code |
| Use Celery, Redis and JWT as in my project | Add advanced or extra features |
| Use internal vanilla CSS | Use Bootstrap or any CSS framework |
| Use simple Vue methods | Nest functions inside functions |
| Keep the frontend minimal | Add responsiveness or animations |
| Ask before renaming or adding models | Rename or add models without asking |

---

## 6. Checklist before handing over

- [ ] Waited until I said "complete"
- [ ] Read my whole project and understood its style
- [ ] Checked every requirement in Section 2
- [ ] Checked the reference project for each requirement
- [ ] Reported Done / Partial / Missing and waited for my reply
- [ ] Asked about model renames and optional models
- [ ] No migrations – database dropped and recreated, single Admin created automatically
- [ ] `backref` used, no joins
- [ ] No helper functions, no `try` / `except`, no error-handling code
- [ ] Celery, Redis and JWT written the same way as my project
- [ ] No new libraries added
- [ ] No Bootstrap – internal vanilla CSS only
- [ ] Simple Vue methods, no nested functions
- [ ] No responsiveness, no animations
- [ ] Listed every file changed and what was added