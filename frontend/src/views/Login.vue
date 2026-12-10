<template>
  <Navbar />
  <div><h1>Login</h1></div>
  <p>Admin: admin@example.com / 123. Examiners are added by admin. Students can sign up.</p>
  <form @submit.prevent="login">
    <div>
      <label>Email:</label>
      <input type="email" id="email" v-model="email" required />
    </div>
    <div>
      <label>Password:</label>
      <input type="password" id="password" v-model="password" required />
    </div>
    <button type="submit">Login</button>
    <div>{{ message }}</div>
  </form>
</template>

<script setup>
import Navbar from '../components/Navbar.vue'
import { ref } from 'vue'
import axios from 'axios'

const email = ref('')
const password = ref('')
const message = ref('')

const login = async () => {
  message.value = ''
  const response = await axios.post('http://127.0.0.1:5000/login', {
    email: email.value,
    password: password.value
  })
  message.value = response.data.message
  if (response.data.token) {
    localStorage.setItem('token', response.data.token)
    localStorage.setItem('role', response.data.role)
    localStorage.setItem('name', response.data.name)
    if (response.data.role === 'admin') {
      window.location.href = '/admin'
    }
    if (response.data.role === 'examiner') {
      window.location.href = '/examiner'
    }
    if (response.data.role === 'student') {
      window.location.href = '/student'
    }
  }
}
</script>
