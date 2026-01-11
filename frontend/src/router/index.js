import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import Dashboard from '../views/Dashboard.vue'
import Scan from '../views/Scan.vue'
import Policies from '../views/Policies.vue'
import History from '../views/History.vue'
import Login from '../views/Login.vue'
import ScanDetails from '../views/ScanDetails.vue'

const router = createRouter({
    history: createWebHistory(import.meta.env.BASE_URL),
    routes: [
        {
            path: '/login',
            name: 'login',
            component: Login,
            meta: { public: true }
        },
        {
            path: '/',
            name: 'dashboard',
            component: Dashboard
        },
        {
            path: '/scan',
            name: 'scan',
            component: Scan
        },
        {
            path: '/scan/:id',
            name: 'scan-details',
            component: ScanDetails
        },
        {
            path: '/policies',
            name: 'policies',
            component: Policies
        },
        {
            path: '/history',
            name: 'history',
            component: History
        }
    ]
})

router.beforeEach((to, from, next) => {
    const authStore = useAuthStore()

    if (!to.meta.public && !authStore.isAuthenticated()) {
        next({ name: 'login' })
    } else {
        next()
    }
})

export default router
