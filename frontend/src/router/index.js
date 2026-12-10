import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import About from '../views/About.vue'
import Signup from '../views/Signup.vue'
import Login from '../views/Login.vue'
import Admin from '../views/Admin.vue'
import AddCourse from '../views/AddCourse.vue'
import AddExam from '../views/AddExam.vue'
import Examiner from '../views/Examiner.vue'
import Student from '../views/Student.vue'
import Courses from '../views/Courses.vue'
import Exam from '../views/Exam.vue'

const routes = [
  { path: '/', component: Home },
  { path: '/about', component: About },
  { path: '/signup', component: Signup },
  { path: '/login', component: Login },
  { path: '/admin', component: Admin },
  { path: '/add_course', component: AddCourse },
  { path: '/add_exam', component: AddExam },
  { path: '/examiner', component: Examiner },
  { path: '/student', component: Student },
  { path: '/courses', component: Courses },
  { path: '/exam', component: Exam }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
