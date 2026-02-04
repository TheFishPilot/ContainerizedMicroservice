import { defineStore } from 'pinia'
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const useUserStore = defineStore('users', {
  state: () => ({
    users: [] as any[],
    loading: false,
    error: null as string | null,
    stats: {
      total: 0,
      active: 0,
      newToday: 0
    }
  }),

  getters: {
    activeUsers: (state) => state.users.filter(user => user.status === 'active'),
    userCount: (state) => state.users.length
  },

  actions: {
    async fetchUsers() {
      this.loading = true
      this.error = null
      
      try {
        const response = await axios.get(`${API_BASE_URL}/api/users`)
        this.users = response.data.users
        this.stats = response.data.stats
      } catch (error) {
        this.error = error instanceof Error ? error.message : 'Failed to fetch users'
        console.error('Error fetching users:', error)
      } finally {
        this.loading = false
      }
    },

    async createUser(userData: any) {
      try {
        const response = await axios.post(`${API_BASE_URL}/api/users`, userData)
        this.users.push(response.data)
        await this.fetchUsers() // Refresh stats
        return response.data
      } catch (error) {
        this.error = error instanceof Error ? error.message : 'Failed to create user'
        throw error
      }
    },

    async updateUser(id: number, userData: any) {
      try {
        const response = await axios.put(`${API_BASE_URL}/api/users/${id}`, userData)
        const index = this.users.findIndex(user => user.id === id)
        if (index !== -1) {
          this.users[index] = response.data
        }
        return response.data
      } catch (error) {
        this.error = error instanceof Error ? error.message : 'Failed to update user'
        throw error
      }
    },

    async deleteUser(id: number) {
      try {
        await axios.delete(`${API_BASE_URL}/api/users/${id}`)
        this.users = this.users.filter(user => user.id !== id)
      } catch (error) {
        this.error = error instanceof Error ? error.message : 'Failed to delete user'
        throw error
      }
    },

    clearError() {
      this.error = null
    }
  }
})