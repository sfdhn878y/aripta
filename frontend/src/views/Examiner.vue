<template>
  <Navbar />
  <h1>Examiner Dashboard</h1>
  <p>{{ message }}</p>
  <div class="block">
    <p>Assigned examinations: {{ assigned.length }}</p>
    <p>Created slots: {{ slotCount }}</p>
    <p>Booked students: {{ bookedStudents }}</p>
    <p>Pending evaluations: {{ pending }}</p>
  </div>

  <div class="block">
    <h2>Examinations</h2>
    <p>Exams you already have slots for, plus exams open for slot creation.</p>
    <table><tbody>
      <tr>
        <th>Name</th>
        <th>Course</th>
        <th>Type</th>
        <th>Status</th>
        <th></th>
      </tr>
      <tr v-for="exam in assigned" :key="exam.id">
        <td>{{ exam.exam_name }}</td>
        <td>{{ exam.course_name }}</td>
        <td>{{ exam.exam_type }}</td>
        <td>{{ exam.status }}</td>
        <td><button v-if="exam.has_slot" @click="completeExam(exam.id)">Mark completed</button></td>
      </tr>
    </tbody></table>
  </div>

  <div class="block">
    <h2>Create slot</h2>
    <form @submit.prevent="addSlot">
      <div>
        <label>Examination</label>
        <select v-model="exam_id" required>
          <option v-for="exam in assigned" :key="exam.id" :value="exam.id">{{ exam.exam_name }}</option>
        </select>
      </div>
      <div>
        <label>Date</label>
        <input type="date" v-model="slot_date" required />
      </div>
      <div>
        <label>Start</label>
        <input type="time" v-model="start_time" required />
      </div>
      <div>
        <label>End</label>
        <input type="time" v-model="end_time" required />
      </div>
      <div>
        <label>Capacity</label>
        <input type="number" v-model="max_students" required />
      </div>
      <div>
        <label>Meeting link</label>
        <input type="text" v-model="meeting_link" />
      </div>
      <button type="submit">Create slot</button>
    </form>
  </div>

  <div class="block">
    <h2>My slots</h2>
    <table><tbody>
      <tr>
        <th>Exam</th>
        <th>Date</th>
        <th>Time</th>
        <th>Seats</th>
        <th>Status</th>
        <th></th>
      </tr>
      <tr v-for="slot in slots" :key="slot.id">
        <td>{{ slot.exam_name }}</td>
        <td><input type="date" v-model="slot.slot_date" /></td>
        <td>
          <input type="time" v-model="slot.start_time" />
          <input type="time" v-model="slot.end_time" />
        </td>
        <td><input type="number" v-model="slot.max_students" /></td>
        <td>{{ slot.status }} ({{ slot.available_seats }} left)</td>
        <td>
          <button @click="saveSlot(slot)">Update</button>
          <button @click="removeSlot(slot.id)">Remove</button>
        </td>
      </tr>
    </tbody></table>
  </div>

  <div class="block">
    <h2>Booked students</h2>
    <table><tbody>
      <tr>
        <th>Student</th>
        <th>Exam</th>
        <th>Date</th>
        <th>Status</th>
        <th>Marks</th>
        <th></th>
      </tr>
      <tr v-for="b in bookings" :key="b.booking_id">
        <td>{{ b.student_name }}</td>
        <td>{{ b.exam_name }}</td>
        <td>{{ b.slot_date }} {{ b.start_time }}</td>
        <td>{{ b.status }} {{ b.evaluation_status }}</td>
        <td>{{ b.marks }}</td>
        <td><button @click="pickBooking(b)">Evaluate</button></td>
      </tr>
    </tbody></table>
  </div>

  <div class="block" v-if="bookingId">
    <h2>Evaluate booking {{ bookingId }}</h2>
    <table><tbody>
      <tr>
        <th>Criterion</th>
        <th>Max</th>
        <th>Weightage</th>
        <th>Description</th>
      </tr>
      <tr v-for="r in rubrics" :key="r.id">
        <td>{{ r.criterion_name }}</td>
        <td>{{ r.max_marks }}</td>
        <td>{{ r.weightage }}</td>
        <td>{{ r.description }}</td>
      </tr>
    </tbody></table>
    <form @submit.prevent="submitMarks">
      <div>
        <label>Total marks</label>
        <input type="number" v-model="total_marks" required />
      </div>
      <div>
        <label>Remarks</label>
        <input type="text" v-model="remarks" />
      </div>
      <button type="submit">Submit</button>
    </form>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import Navbar from '../components/Navbar.vue'

const message = ref('')
const assigned = ref([])
const slots = ref([])
const bookings = ref([])
const slotCount = ref(0)
const bookedStudents = ref(0)
const pending = ref(0)
const exam_id = ref('')
const slot_date = ref('')
const start_time = ref('')
const end_time = ref('')
const max_students = ref('')
const meeting_link = ref('')
const bookingId = ref('')
const rubrics = ref([])
const total_marks = ref('')
const remarks = ref('')

const authHeader = () => {
  return { Authorization: 'Bearer ' + localStorage.getItem('token') }
}

const loadDashboard = async () => {
  const response = await axios.get('http://127.0.0.1:5000/examiner/dashboard', { headers: authHeader() })
  assigned.value = response.data.assigned_exams
  slots.value = response.data.slots
  bookings.value = response.data.bookings
  slotCount.value = response.data.slot_count
  bookedStudents.value = response.data.booked_students
  pending.value = response.data.pending_evaluations
}

const addSlot = async () => {
  const response = await axios.post('http://127.0.0.1:5000/addslot', {
    exam_id: exam_id.value,
    slot_date: slot_date.value,
    start_time: start_time.value,
    end_time: end_time.value,
    max_students: max_students.value,
    meeting_link: meeting_link.value
  }, { headers: authHeader() })
  message.value = response.data.message
  loadDashboard()
}

const saveSlot = async (slot) => {
  const response = await axios.post('http://127.0.0.1:5000/updateslot', {
    id: slot.id,
    slot_date: slot.slot_date,
    start_time: slot.start_time,
    end_time: slot.end_time,
    max_students: slot.max_students,
    meeting_link: slot.meeting_link
  }, { headers: authHeader() })
  message.value = response.data.message
  loadDashboard()
}

const removeSlot = async (id) => {
  const response = await axios.post('http://127.0.0.1:5000/deleteslot', { id: id }, { headers: authHeader() })
  message.value = response.data.message
  loadDashboard()
}

const completeExam = async (id) => {
  const response = await axios.post('http://127.0.0.1:5000/completeexam', { exam_id: id }, { headers: authHeader() })
  message.value = response.data.message
  loadDashboard()
}

const pickBooking = async (b) => {
  bookingId.value = b.booking_id
  total_marks.value = b.marks
  remarks.value = b.remarks
  const response = await axios.get('http://127.0.0.1:5000/rubrics/' + b.exam_id, { headers: authHeader() })
  rubrics.value = response.data
}

const submitMarks = async () => {
  const response = await axios.post('http://127.0.0.1:5000/evaluate', {
    booking_id: bookingId.value,
    total_marks: total_marks.value,
    remarks: remarks.value
  }, { headers: authHeader() })
  message.value = response.data.message
  loadDashboard()
}

onMounted(() => {
  if (localStorage.getItem('role') !== 'examiner') {
    window.location.href = '/login'
    return
  }
  loadDashboard()
})
</script>
