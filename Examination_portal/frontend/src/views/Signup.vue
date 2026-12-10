<template>
  <Navbar />
  <div>
    <h1>Student Signup</h1>
  </div>
  <div v-if="message">
    <p>{{ message }}</p>
  </div>
  <form @submit.prevent="signup">
    <div>
      <label>Username:</label>
      <input type="text" id="username" v-model="username" required />
    </div>
    <div>
      <label>Email:</label>
      <input type="email" id="email" v-model="email" required />
    </div>
    <div>
      <label>Password:</label>
      <input type="password" id="password" v-model="password" required />
    </div>
    <div>
      <label>Phone Number:</label>
      <input type="tel" id="ph_no" v-model="ph_no" required />
    </div>
    <div>
      <label>Department:</label>
      <input type="text" id="dept" v-model="dept" required />
    </div>
    <button type="submit">Sign Up</button>
  </form>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import Navbar from '../components/Navbar.vue'

const username = ref('')
const email = ref('')
const password = ref('')
const ph_no = ref('')
const dept = ref('')
const message = ref('')

const signup = async () => {
  message.value = ''
  const response = await axios.post('http://127.0.0.1:5000/signup', {
    username: username.value,
    email: email.value,
    password: password.value,
    ph_no: ph_no.value,
    dept: dept.value
  })
  message.value = response.data.message
}
</script>
