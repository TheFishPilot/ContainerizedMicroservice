import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Users from '../views/Users.vue'
import Health from '../views/Health.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/users',
    name: 'Users',
    component: Users
  },
  {
    path: '/health',
    name: 'Health',
    component: Health
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router