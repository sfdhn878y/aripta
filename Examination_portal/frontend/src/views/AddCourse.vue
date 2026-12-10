<template>
  <Navbar />
  <div><h1>{{ course_id ? 'Update Course' : 'Add Course' }}</h1></div>
  <p>{{ message }}</p>
  <form @submit.prevent="saveCourse">
    <div>
      <label>Course Code:</label>
      <input type="text" v-model="course_code" required />
    </div>
    <div>
      <label>Course Name:</label>
      <input type="text" v-model="course_name" required />
    </div>
    <div>
      <label>Department:</label>
      <input type="text" v-model="dept" required />
    </div>
    <div>
      <label>Description:</label>
      <input type="text" v-model="description" required />
    </div>
    <div>
      <label>Status:</label>
      <select v-model="status" required>
        <option value="active">Active</option>
        <option value="inactive">Inactive</option>
      </select>
    </div>
    <button type="submit">Save Course</button>
  </form>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import Navbar from '../components/Navbar.vue'

const route = useRoute()
const course_id = ref('')
const course_code = ref('')
const course_name = ref('')
const dept = ref('')
const description = ref('')
const status = ref('active')
const message = ref('')

const authHeader = () => {
  return { Authorization: 'Bearer ' + localStorage.getItem('token') }
}

const saveCourse = async () => {
  const body = {
    course_code: course_code.value,
    course_name: course_name.value,
    dept: dept.value,
    description: description.value,
    status: status.value
  }
  let response
  if (course_id.value) {
    body.id = course_id.value
    response = await axios.post('http://127.0.0.1:5000/updatecourse', body, { headers: authHeader() })
  } else {
    response = await axios.post('http://127.0.0.1:5000/addcourse', body, { headers: authHeader() })
  }
  message.value = response.data.message
}

const loadCourse = async () => {
  const response = await axios.get('http://127.0.0.1:5000/courses', { headers: authHeader() })
  for (let i = 0; i < response.data.length; i++) {
    if (String(response.data[i].id) === String(route.query.id)) {
      course_id.value = response.data[i].id
      course_code.value = response.data[i].course_code
      course_name.value = response.data[i].course_name
      dept.value = response.data[i].dept
      description.value = response.data[i].description
      status.value = response.data[i].status
    }
  }
}

onMounted(() => {
  if (localStorage.getItem('role') !== 'admin') {
    window.location.href = '/login'
    return
  }
  if (route.query.id) {
    loadCourse()
  }
})
</script>
