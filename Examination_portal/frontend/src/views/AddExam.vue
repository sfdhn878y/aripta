<template>
  <Navbar />
  <div><h1>{{ exam_id ? 'Update Exam' : 'Add Exam' }}</h1></div>
  <p>{{ message }}</p>
  <form @submit.prevent="saveExam">
    <div>
      <label>Exam Name:</label>
      <input type="text" v-model="exam_name" required />
    </div>
    <div>
      <label>Exam Description / instructions:</label>
      <input type="text" v-model="exam_description" />
    </div>
    <div>
      <label>Course:</label>
      <select v-model="course_id" required>
        <option v-for="course in courses" :key="course.id" :value="course.id">
          {{ course.course_code }} - {{ course.course_name }}
        </option>
      </select>
    </div>
    <div>
      <label>Slot Create Start:</label>
      <input type="datetime-local" v-model="slot_create_start" required />
    </div>
    <div>
      <label>Slot Create End:</label>
      <input type="datetime-local" v-model="slot_create_end" required />
    </div>
    <div>
      <label>Student Booking Start:</label>
      <input type="datetime-local" v-model="student_booking_start" required />
    </div>
    <div>
      <label>Student Booking End:</label>
      <input type="datetime-local" v-model="student_booking_end" required />
    </div>
    <div>
      <label>Exam Start Date:</label>
      <input type="datetime-local" v-model="exam_start_date" required />
    </div>
    <div>
      <label>Exam End Date:</label>
      <input type="datetime-local" v-model="exam_end_date" required />
    </div>
    <div>
      <label>Duration (in minutes):</label>
      <input type="number" v-model="duration" required />
    </div>
    <div>
      <label>Exam Type:</label>
      <select v-model="exam_type" required>
        <option value="Viva">Viva</option>
        <option value="Practical">Practical</option>
        <option value="Project Demo">Project Demo</option>
        <option value="Assessment">Assessment</option>
      </select>
    </div>
    <div>
      <label>Max Marks:</label>
      <input type="number" v-model="max_marks" required />
    </div>
    <div>
      <label>Status:</label>
      <select v-model="status" required>
        <option value="Draft">Draft</option>
        <option value="Slot Creation">Slot Creation</option>
        <option value="Booking Open">Booking Open</option>
        <option value="Closed">Closed</option>
        <option value="Completed">Completed</option>
      </select>
    </div>
    <button type="submit">Save Exam</button>
  </form>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import Navbar from '../components/Navbar.vue'

const route = useRoute()
const courses = ref([])
const exam_id = ref('')
const exam_name = ref('')
const exam_description = ref('')
const course_id = ref('')
const slot_create_start = ref('')
const slot_create_end = ref('')
const student_booking_start = ref('')
const student_booking_end = ref('')
const exam_start_date = ref('')
const exam_end_date = ref('')
const duration = ref('')
const exam_type = ref('Viva')
const max_marks = ref('')
const status = ref('Draft')
const message = ref('')

const authHeader = () => {
  return { Authorization: 'Bearer ' + localStorage.getItem('token') }
}

const loadCourses = async () => {
  const response = await axios.get('http://127.0.0.1:5000/courses', { headers: authHeader() })
  courses.value = response.data
}

const loadExam = async () => {
  const response = await axios.get('http://127.0.0.1:5000/exams', { headers: authHeader() })
  for (let i = 0; i < response.data.length; i++) {
    if (String(response.data[i].id) === String(route.query.id)) {
      const exam = response.data[i]
      exam_id.value = exam.id
      exam_name.value = exam.exam_name
      exam_description.value = exam.exam_description
      course_id.value = exam.course_id
      slot_create_start.value = exam.slot_create_start.slice(0, 16)
      slot_create_end.value = exam.slot_create_end.slice(0, 16)
      student_booking_start.value = exam.student_booking_start.slice(0, 16)
      student_booking_end.value = exam.student_booking_end.slice(0, 16)
      exam_start_date.value = exam.exam_start_date.slice(0, 16)
      exam_end_date.value = exam.exam_end_date.slice(0, 16)
      duration.value = exam.duration
      exam_type.value = exam.exam_type
      max_marks.value = exam.max_marks
      status.value = exam.status
    }
  }
}

const saveExam = async () => {
  const body = {
    exam_name: exam_name.value,
    exam_description: exam_description.value,
    course_id: course_id.value,
    slot_create_start: slot_create_start.value,
    slot_create_end: slot_create_end.value,
    student_booking_start: student_booking_start.value,
    student_booking_end: student_booking_end.value,
    exam_start_date: exam_start_date.value,
    exam_end_date: exam_end_date.value,
    duration: duration.value,
    exam_type: exam_type.value,
    max_marks: max_marks.value,
    status: status.value
  }
  let response
  if (exam_id.value) {
    body.id = exam_id.value
    response = await axios.post('http://127.0.0.1:5000/updateexam', body, { headers: authHeader() })
  } else {
    response = await axios.post('http://127.0.0.1:5000/addexam', body, { headers: authHeader() })
  }
  message.value = response.data.message
}

onMounted(() => {
  if (localStorage.getItem('role') !== 'admin') {
    window.location.href = '/login'
    return
  }
  loadCourses()
  if (route.query.id) {
    loadExam()
  }
})
</script>
