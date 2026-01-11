import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '../services/api'
import { useRouter } from 'vue-router'

export const useAuthStore = defineStore('auth', () => {
    const token = ref(localStorage.getItem('token') || null)
    const username = ref(localStorage.getItem('username') || null)
    const router = useRouter()

    const login = async (user, pass) => {
        try {
            const response = await api.login(user, pass)
            const accessToken = response.data.access_token

            token.value = accessToken
            username.value = user

            localStorage.setItem('token', accessToken)
            localStorage.setItem('username', user)

            return true
        } catch (error) {
            console.error('Login failed:', error)
            throw error
        }
    }

    const logout = () => {
        token.value = null
        username.value = null
        localStorage.removeItem('token')
        localStorage.removeItem('username')
        // We can't use router here directly effectively in some setups, but we can return or let caller handle redirect
        // Or we handle it in component
    }

    const isAuthenticated = () => !!token.value

    return { token, username, login, logout, isAuthenticated }
})
