<template>
  <Navbar />
  <h1>Admin Dashboard</h1>
  <p>{{ message }}</p>

  <div class="block">
    <p>Courses: {{ stats.courses }}</p>
    <p>Examinations: {{ stats.exams }}</p>
    <p>Students: {{ stats.students }}</p>
    <p>Examiners: {{ stats.examiners }}</p>
    <p>Slots: {{ stats.slots }}</p>
    <p>Bookings: {{ stats.bookings }}</p>
    <a href="/add_course">Add Course</a>
    <a href="/courses">Courses</a>
    <a href="/add_exam">Add Exam</a>
    <a href="/exam">Rubrics</a>
  </div>

  <div class="block">
    <h2>Search</h2>
    <input v-model="q" placeholder="name, email, exam" />
    <button @click="searchAll">Search</button>
    <div v-if="searchResult.students">
      <p>Students</p>
      <p v-for="s in searchResult.students" :key="'s' + s.id">{{ s.name }} - {{ s.email }}</p>
      <p>Examiners</p>
      <p v-for="ex in searchResult.examiners" :key="'e' + ex.id">{{ ex.name }} - {{ ex.email }}</p>
      <p>Examinations</p>
      <p v-for="exam in searchResult.exams" :key="'x' + exam.id">{{ exam.exam_name }} - {{ exam.course_name }} - {{ exam.status }}</p>
      <p>Bookings</p>
      <p v-for="b in searchResult.bookings" :key="'b' + b.id">{{ b.student_name }} - {{ b.exam_name }} - {{ b.status }}</p>
    </div>
  </div>

  <div class="block">
    <h2>Add examiner</h2>
    <form @submit.prevent="addExaminer">
      <input v-model="exName" placeholder="Name" required />
      <input v-model="exEmail" placeholder="Email" required />
      <input v-model="exPassword" placeholder="Password" required />
      <input v-model="exPhone" placeholder="Phone" />
      <input v-model="exDept" placeholder="Department" required />
      <input v-model="exSpec" placeholder="Specialization" required />
      <input v-model="exAch" placeholder="Achievements" />
      <button type="submit">Add examiner</button>
    </form>
    <table><tbody>
      <tr>
        <th>Name</th>
        <th>Email</th>
        <th>Department</th>
        <th>Specialization</th>
        <th></th>
      </tr>
      <tr v-for="ex in examiners" :key="ex.id">
        <td><input v-model="ex.name" /></td>
        <td>{{ ex.email }}</td>
        <td><input v-model="ex.department" /></td>
        <td><input v-model="ex.specialization" /></td>
        <td>
          <button @click="saveExaminer(ex)">Save</button>
          <button @click="removeExaminer(ex.id)">Remove</button>
        </td>
      </tr>
    </tbody></table>
  </div>

  <div class="block">
    <h2>Students</h2>
    <table><tbody>
      <tr>
        <th>Name</th>
        <th>Email</th>
        <th>Department</th>
        <th>Session</th>
        <th></th>
      </tr>
      <tr v-for="s in students" :key="s.id">
        <td>{{ s.name }}</td>
        <td>{{ s.email }}</td>
        <td>{{ s.department }}</td>
        <td>{{ s.session }}</td>
        <td><button @click="removeStudent(s.id)">Remove</button></td>
      </tr>
    </tbody></table>
  </div>

  <div class="block">
    <h2>Examinations</h2>
    <p>All examinations, including completed ones.</p>
    <table><tbody>
      <tr>
        <th>Name</th>
        <th>Course</th>
        <th>Type</th>
        <th>Status</th>
        <th></th>
      </tr>
      <tr v-for="exam in exams" :key="exam.id">
        <td>{{ exam.exam_name }}</td>
        <td>{{ exam.course_name }}</td>
        <td>{{ exam.exam_type }}</td>
        <td>
          <select v-model="exam.status">
            <option value="Draft">Draft</option>
            <option value="Slot Creation">Slot Creation</option>
            <option value="Booking Open">Booking Open</option>
            <option value="Closed">Closed</option>
            <option value="Completed">Completed</option>
          </select>
        </td>
        <td>
          <button @click="setStatus(exam)">Save status</button>
          <button @click="publish(exam.id)">Publish results</button>
          <button @click="removeExam(exam.id)">Remove</button>
          <a :href="'/add_exam?id=' + exam.id">Edit</a>
          <a :href="'/exam?id=' + exam.id">Rubrics</a>
        </td>
      </tr>
    </tbody></table>
  </div>

  <div class="block">
    <h2>All slots</h2>
    <table><tbody>
      <tr>
        <th>Id</th>
        <th>Exam</th>
        <th>Examiner</th>
        <th>Date</th>
        <th>Time</th>
        <th>Seats</th>
        <th>Status</th>
      </tr>
      <tr v-for="slot in slots" :key="slot.id">
        <td>{{ slot.id }}</td>
        <td>{{ slot.exam_name }}</td>
        <td>{{ slot.examiner_name }}</td>
        <td>{{ slot.slot_date }}</td>
        <td>{{ slot.start_time }} - {{ slot.end_time }}</td>
        <td>{{ slot.available_seats }} / {{ slot.max_students }}</td>
        <td>{{ slot.status }}</td>
      </tr>
    </tbody></table>
  </div>

  <div class="block">
    <h2>Bookings</h2>
    <p>Move a booking to another slot id of the same exam to reschedule or change the examiner.</p>
    <table><tbody>
      <tr>
        <th>Id</th>
        <th>Student</th>
        <th>Exam</th>
        <th>Slot</th>
        <th>Date</th>
        <th>Examiner</th>
        <th>Status</th>
        <th>Marks</th>
        <th>New slot id</th>
        <th></th>
      </tr>
      <tr v-for="b in bookings" :key="b.id">
        <td>{{ b.id }}</td>
        <td>{{ b.student_name }}</td>
        <td>{{ b.exam_name }}</td>
        <td>{{ b.slot_id }}</td>
        <td>{{ b.slot_date }} {{ b.start_time }}</td>
        <td>{{ b.examiner_name }}</td>
        <td>{{ b.status }}</td>
        <td>{{ b.marks }}</td>
        <td><input v-model="b.new_slot_id" /></td>
        <td><button @click="moveBooking(b)">Move</button></td>
      </tr>
    </tbody></table>
  </div>

  <div class="block">
    <h2>Reports</h2>
    <button @click="loadReports">Load report</button>
    <div v-if="report.examinations_conducted !== undefined">
      <p>Examinations conducted: {{ report.examinations_conducted }}</p>
      <p>Students evaluated: {{ report.students_evaluated }}</p>
      <p>Completed bookings: {{ report.completed_bookings }}</p>
      <p>Pending evaluations: {{ report.pending_evaluations }}</p>
      <p>Most active examiner: {{ report.most_active_examiner }}</p>
      <p v-for="ex in report.examiners" :key="ex.name">{{ ex.name }}: {{ ex.evaluations }} evaluations</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import Navbar from '../components/Navbar.vue'

const message = ref('')
const stats = ref({})
const q = ref('')
const searchResult = ref({})
const examiners = ref([])
const students = ref([])
const exams = ref([])
const slots = ref([])
const bookings = ref([])
const report = ref({})
const exName = ref('')
const exEmail = ref('')
const exPassword = ref('')
const exPhone = ref('')
const exDept = ref('')
const exSpec = ref('')
const exAch = ref('')

const authHeader = () => {
  return { Authorization: 'Bearer ' + localStorage.getItem('token') }
}

const loadDashboard = async () => {
  const response = await axios.get('http://127.0.0.1:5000/admin/dashboard', { headers: authHeader() })
  stats.value = response.data
}

const loadExaminers = async () => {
  const response = await axios.get('http://127.0.0.1:5000/examiners', { headers: authHeader() })
  examiners.value = response.data
}

const loadStudents = async () => {
  const response = await axios.get('http://127.0.0.1:5000/students', { headers: authHeader() })
  students.value = response.data
}

const loadExams = async () => {
  const response = await axios.get('http://127.0.0.1:5000/exams', { headers: authHeader() })
  exams.value = response.data
}

const loadSlots = async () => {
  const response = await axios.get('http://127.0.0.1:5000/allslots', { headers: authHeader() })
  slots.value = response.data
}

const loadBookings = async () => {
  const response = await axios.get('http://127.0.0.1:5000/bookings', { headers: authHeader() })
  bookings.value = response.data
}

const searchAll = async () => {
  const response = await axios.get('http://127.0.0.1:5000/search', {
    params: { q: q.value },
    headers: authHeader()
  })
  searchResult.value = response.data
}

const addExaminer = async () => {
  const response = await axios.post('http://127.0.0.1:5000/addexaminer', {
    name: exName.value,
    email: exEmail.value,
    password: exPassword.value,
    ph_no: exPhone.value,
    department: exDept.value,
    specialization: exSpec.value,
    achievements: exAch.value
  }, { headers: authHeader() })
  message.value = response.data.message
  loadExaminers()
  loadDashboard()
}

const saveExaminer = async (ex) => {
  const response = await axios.post('http://127.0.0.1:5000/updateexaminer', {
    id: ex.id,
    name: ex.name,
    ph_no: ex.ph_no,
    department: ex.department,
    specialization: ex.specialization,
    achievements: ex.achievements
  }, { headers: authHeader() })
  message.value = response.data.message
}

const removeExaminer = async (id) => {
  const response = await axios.post('http://127.0.0.1:5000/deleteexaminer', { id: id }, { headers: authHeader() })
  message.value = response.data.message
  loadExaminers()
  loadDashboard()
}

const removeStudent = async (id) => {
  const response = await axios.post('http://127.0.0.1:5000/deletestudent', { id: id }, { headers: authHeader() })
  message.value = response.data.message
  loadStudents()
  loadDashboard()
}

const setStatus = async (exam) => {
  const response = await axios.post('http://127.0.0.1:5000/examstatus', {
    exam_id: exam.id,
    status: exam.status
  }, { headers: authHeader() })
  message.value = response.data.message
  loadExams()
}

const publish = async (examId) => {
  const response = await axios.post('http://127.0.0.1:5000/publish', { exam_id: examId }, { headers: authHeader() })
  message.value = response.data.message
}

const removeExam = async (id) => {
  const response = await axios.post('http://127.0.0.1:5000/deleteexam', { id: id }, { headers: authHeader() })
  message.value = response.data.message
  loadExams()
  loadDashboard()
}

const moveBooking = async (b) => {
  const response = await axios.post('http://127.0.0.1:5000/reschedule', {
    booking_id: b.id,
    slot_id: b.new_slot_id
  }, { headers: authHeader() })
  message.value = response.data.message
  loadBookings()
  loadSlots()
}

const loadReports = async () => {
  const response = await axios.get('http://127.0.0.1:5000/reports', { headers: authHeader() })
  report.value = response.data
}

onMounted(() => {
  if (localStorage.getItem('role') !== 'admin') {
    window.location.href = '/login'
    return
  }
  loadDashboard()
  loadExaminers()
  loadStudents()
  loadExams()
  loadSlots()
  loadBookings()
})
</script>
