<template>
  <div class="nav">
    <a href="/">Home</a>
    <a href="/login">Login</a>
    <a href="/signup">Signup</a>
    <a v-if="role === 'admin'" href="/admin">Admin</a>
    <a v-if="role === 'admin'" href="/add_course">Add Course</a>
    <a v-if="role === 'admin'" href="/courses">Courses</a>
    <a v-if="role === 'admin'" href="/add_exam">Add Exam</a>
    <a v-if="role === 'examiner'" href="/examiner">Examiner</a>
    <a v-if="role === 'student'" href="/student">Student</a>
    <a v-if="role" href="#" @click.prevent="logout">Logout</a>
  </div>
</template>

<script setup>
import { ref } from 'vue'

const role = ref(localStorage.getItem('role'))

const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('role')
  localStorage.removeItem('name')
  window.location.href = '/login'
}
</script>
