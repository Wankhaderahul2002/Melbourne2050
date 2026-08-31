import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import TodayView from '@/views/TodayView.vue'
import FutureView from '@/views/FutureView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),

  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },

    {
      path: '/today',
      name: 'today',
      component: TodayView,
    },
    {
      path: '/projection',
      name: 'projection',
      component: FutureView,
    },
  ],
})

export default router
