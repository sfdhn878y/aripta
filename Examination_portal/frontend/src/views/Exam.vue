<template>
  <Navbar />
  <h1>Examination Rubrics</h1>
  <p>{{ message }}</p>
  <div v-if="!examId" class="block">
    <p>Pick an examination.</p>
    <p v-for="exam in exams" :key="exam.id">
      <a :href="'/exam?id=' + exam.id">{{ exam.exam_name }}</a> ({{ exam.status }})
    </p>
  </div>
  <div v-if="examId">
    <form @submit.prevent="saveRubric">
      <input type="hidden" v-model="rubric_id" />
      <div>
        <label>Criterion:</label>
        <input type="text" v-model="criterion_name" required />
      </div>
      <div>
        <label>Max marks:</label>
        <input type="number" v-model="max_marks" required />
      </div>
      <div>
        <label>Weightage:</label>
        <input type="number" v-model="weightage" required />
      </div>
      <div>
        <label>Description:</label>
        <input type="text" v-model="description" />
      </div>
      <button type="submit">Save rubric</button>
    </form>
    <table><tbody>
      <tr>
        <th>Criterion</th>
        <th>Max marks</th>
        <th>Weightage</th>
        <th>Description</th>
        <th></th>
      </tr>
      <tr v-for="rubric in rubrics" :key="rubric.id">
        <td>{{ rubric.criterion_name }}</td>
        <td>{{ rubric.max_marks }}</td>
        <td>{{ rubric.weightage }}</td>
        <td>{{ rubric.description }}</td>
        <td>
          <button @click="editRubric(rubric)">Edit</button>
          <button @click="removeRubric(rubric.id)">Remove</button>
        </td>
      </tr>
    </tbody></table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import Navbar from '../components/Navbar.vue'

const route = useRoute()
const examId = ref(route.query.id || '')
const exams = ref([])
const rubrics = ref([])
const rubric_id = ref('')
const criterion_name = ref('')
const max_marks = ref('')
const weightage = ref('')
const description = ref('')
const message = ref('')

const authHeader = () => {
  return { Authorization: 'Bearer ' + localStorage.getItem('token') }
}

const loadExams = async () => {
  const response = await axios.get('http://127.0.0.1:5000/exams', { headers: authHeader() })
  exams.value = response.data
}

const loadRubrics = async () => {
  const response = await axios.get('http://127.0.0.1:5000/rubrics/' + examId.value, { headers: authHeader() })
  rubrics.value = response.data
}

const saveRubric = async () => {
  const body = {
    criterion_name: criterion_name.value,
    max_marks: max_marks.value,
    weightage: weightage.value,
    description: description.value,
    exam_id: examId.value
  }
  let response
  if (rubric_id.value) {
    body.id = rubric_id.value
    response = await axios.post('http://127.0.0.1:5000/updaterubric', body, { headers: authHeader() })
  } else {
    response = await axios.post('http://127.0.0.1:5000/addrubric', body, { headers: authHeader() })
  }
  message.value = response.data.message
  rubric_id.value = ''
  criterion_name.value = ''
  max_marks.value = ''
  weightage.value = ''
  description.value = ''
  loadRubrics()
}

const editRubric = (rubric) => {
  rubric_id.value = rubric.id
  criterion_name.value = rubric.criterion_name
  max_marks.value = rubric.max_marks
  weightage.value = rubric.weightage
  description.value = rubric.description
}

const removeRubric = async (id) => {
  const response = await axios.post('http://127.0.0.1:5000/deleterubric', { id: id }, { headers: authHeader() })
  message.value = response.data.message
  loadRubrics()
}

onMounted(() => {
  if (localStorage.getItem('role') !== 'admin') {
    window.location.href = '/login'
    return
  }
  if (examId.value) {
    loadRubrics()
  } else {
    loadExams()
  }
})
</script>
