<template>
  <Navbar />
  <h1>Student Dashboard</h1>
  <p>{{ message }}</p>

  <div class="block">
    <p>Available examinations: {{ info.available_exams }}</p>
    <p>Available slots: {{ info.available_slots }}</p>
    <p>Upcoming: {{ info.upcoming ? info.upcoming.length : 0 }}</p>
    <p>Booked slots: {{ info.booked ? info.booked.length : 0 }}</p>
    <p>Published results: {{ info.results ? info.results.length : 0 }}</p>
  </div>

  <div class="block">
    <h2>Profile</h2>
    <form @submit.prevent="saveProfile">
      <div>
        <label>Name</label>
        <input v-model="name" required />
      </div>
      <div>
        <label>Email</label>
        <input :value="info.email" disabled />
      </div>
      <div>
        <label>Phone</label>
        <input v-model="ph_no" />
      </div>
      <div>
        <label>Department</label>
        <input v-model="dept" />
      </div>
      <button type="submit">Update profile</button>
    </form>
  </div>

  <div class="block">
    <h2>Examinations</h2>
    <input v-model="q" placeholder="search name or course" />
    <select v-model="examType">
      <option value="">All types</option>
      <option value="Viva">Viva</option>
      <option value="Practical">Practical</option>
      <option value="Project Demo">Project Demo</option>
      <option value="Assessment">Assessment</option>
    </select>
    <button @click="loadExams">Search</button>
    <table><tbody>
      <tr>
        <th>Name</th>
        <th>Course</th>
        <th>Type</th>
        <th>Status</th>
        <th>Instructions</th>
        <th></th>
      </tr>
      <tr v-for="exam in exams" :key="exam.id">
        <td>{{ exam.exam_name }}</td>
        <td>{{ exam.course_name }}</td>
        <td>{{ exam.exam_type }}</td>
        <td>{{ exam.status }}</td>
        <td>{{ exam.exam_description }}</td>
        <td><button @click="loadSlots(exam.id)">Slots</button></td>
      </tr>
    </tbody></table>
  </div>

  <div class="block">
    <h2>Slots</h2>
    <table><tbody>
      <tr>
        <th>Date</th>
        <th>Time</th>
        <th>Examiner</th>
        <th>Seats</th>
        <th>Status</th>
        <th>Link</th>
        <th></th>
      </tr>
      <tr v-for="slot in slots" :key="slot.id">
        <td>{{ slot.slot_date }}</td>
        <td>{{ slot.start_time }} - {{ slot.end_time }}</td>
        <td>{{ slot.examiner_name }}</td>
        <td>{{ slot.available_seats }} / {{ slot.max_students }}</td>
        <td>{{ slot.status }}</td>
        <td>{{ slot.meeting_link }}</td>
        <td><button @click="book(slot.id)">Book</button></td>
      </tr>
    </tbody></table>
  </div>

  <div class="block">
    <h2>Upcoming</h2>
    <p v-for="b in info.upcoming" :key="'u' + b.booking_id">
      {{ b.exam_name }} on {{ b.date }} {{ b.start_time }} with {{ b.examiner }} ({{ b.exam_status }})
    </p>
  </div>

  <div class="block">
    <h2>Booking history</h2>
    <table><tbody>
      <tr>
        <th>Exam</th>
        <th>Course</th>
        <th>Date</th>
        <th>Examiner</th>
        <th>Status</th>
        <th>Exam status</th>
        <th></th>
      </tr>
      <tr v-for="b in info.booked" :key="b.booking_id">
        <td>{{ b.exam_name }}</td>
        <td>{{ b.course }}</td>
        <td>{{ b.date }} {{ b.start_time }}</td>
        <td>{{ b.examiner }}</td>
        <td>{{ b.status }}</td>
        <td>{{ b.exam_status }}</td>
        <td>
          <button v-if="b.status === 'Booked'" @click="cancel(b.booking_id)">Cancel</button>
        </td>
      </tr>
    </tbody></table>
  </div>

  <div class="block">
    <h2>Published results</h2>
    <table><tbody>
      <tr>
        <th>Exam</th>
        <th>Course</th>
        <th>Date</th>
        <th>Examiner</th>
        <th>Marks</th>
        <th>Remarks</th>
      </tr>
      <tr v-for="r in info.results" :key="r.exam_name + r.date">
        <td>{{ r.exam_name }}</td>
        <td>{{ r.course }}</td>
        <td>{{ r.date }}</td>
        <td>{{ r.examiner }}</td>
        <td>{{ r.marks }}</td>
        <td>{{ r.remarks }}</td>
      </tr>
    </tbody></table>
  </div>

  <div class="block">
    <h2>Export history</h2>
    <button @click="startExport">Export CSV</button>
    <button @click="downloadCsv">Download CSV</button>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import Navbar from '../components/Navbar.vue'

const message = ref('')
const info = ref({ upcoming: [], booked: [], results: [] })
const exams = ref([])
const slots = ref([])
const q = ref('')
const examType = ref('')
const name = ref('')
const ph_no = ref('')
const dept = ref('')

const authHeader = () => {
  return { Authorization: 'Bearer ' + localStorage.getItem('token') }
}

const loadDashboard = async () => {
  const response = await axios.get('http://127.0.0.1:5000/student/dashboard', { headers: authHeader() })
  info.value = response.data
  name.value = response.data.name
  ph_no.value = response.data.ph_no
  dept.value = response.data.dept
}

const saveProfile = async () => {
  const response = await axios.post('http://127.0.0.1:5000/profile', {
    name: name.value,
    ph_no: ph_no.value,
    dept: dept.value
  }, { headers: authHeader() })
  message.value = response.data.message
  loadDashboard()
}

const loadExams = async () => {
  const response = await axios.get('http://127.0.0.1:5000/exams', {
    params: { q: q.value, exam_type: examType.value },
    headers: authHeader()
  })
  exams.value = response.data
}

const loadSlots = async (examId) => {
  const response = await axios.get('http://127.0.0.1:5000/schedule/' + examId, { headers: authHeader() })
  slots.value = response.data
}

const book = async (slotId) => {
  const response = await axios.post('http://127.0.0.1:5000/book', { slot_id: slotId }, { headers: authHeader() })
  message.value = response.data.message
  loadDashboard()
  loadExams()
}

const cancel = async (bookingId) => {
  const response = await axios.post('http://127.0.0.1:5000/cancelbooking', { booking_id: bookingId }, { headers: authHeader() })
  message.value = response.data.message
  loadDashboard()
}

const startExport = async () => {
  const response = await axios.post('http://127.0.0.1:5000/export', {}, { headers: authHeader() })
  message.value = response.data.message
}

const downloadCsv = async () => {
  const response = await axios.get('http://127.0.0.1:5000/download_export', {
    headers: authHeader(),
    responseType: 'blob'
  })
  const url = window.URL.createObjectURL(response.data)
  const link = document.createElement('a')
  link.href = url
  link.download = 'examination_history.csv'
  link.click()
}

onMounted(() => {
  if (localStorage.getItem('role') !== 'student') {
    window.location.href = '/login'
    return
  }
  loadDashboard()
  loadExams()
})
</script>
