<template>
  <Navbar />
  <h1>Courses</h1>
  <p>{{ message }}</p>
  <p><a href="/add_course">Add course</a></p>
  <table><tbody>
    <tr>
      <th>Code</th>
      <th>Name</th>
      <th>Department</th>
      <th>Status</th>
      <th></th>
    </tr>
    <tr v-for="course in courses" :key="course.id">
      <td>{{ course.course_code }}</td>
      <td>{{ course.course_name }}</td>
      <td>{{ course.dept }}</td>
      <td>{{ course.status }}</td>
      <td>
        <a :href="'/add_course?id=' + course.id">Edit</a>
        <button @click="removeCourse(course.id)">Remove</button>
      </td>
    </tr>
  </tbody></table>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import Navbar from '../components/Navbar.vue'

const courses = ref([])
const message = ref('')

const authHeader = () => {
  return { Authorization: 'Bearer ' + localStorage.getItem('token') }
}

const loadCourses = async () => {
  const response = await axios.get('http://127.0.0.1:5000/courses', { headers: authHeader() })
  courses.value = response.data
}

const removeCourse = async (id) => {
  const response = await axios.post('http://127.0.0.1:5000/deletecourse', { id: id }, { headers: authHeader() })
  message.value = response.data.message
  loadCourses()
}

onMounted(() => {
  if (localStorage.getItem('role') !== 'admin') {
    window.location.href = '/login'
    return
  }
  loadCourses()
})
</script>
