import { defineStore } from 'pinia'
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export const useHealthStore = defineStore('health', {
  state: () => ({
    status: {
      backend: 'unknown',
      redis: 'unknown',
      database: 'unknown'
    } as Record<string, string>,
    lastCheck: null as Date | null,
    metrics: {
      uptime: 0,
      requests_per_minute: 0,
      memory_usage: 0,
      cache_hit_rate: 0
    }
  }),

  getters: {
    isHealthy: (state) => {
      return Object.values(state.status).every(status => status === 'healthy')
    }
  },

  actions: {
    async checkHealth() {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/health`)
        this.status = response.data.status
        this.metrics = response.data.metrics
        this.lastCheck = new Date()
        return this.status
      } catch (error) {
        this.status = {
          backend: 'unhealthy',
          redis: 'unknown',
          database: 'unknown'
        }
        throw error
      }
    },

    async getDetailedMetrics() {
      try {
        const response = await axios.get(`${API_BASE_URL}/api/metrics`)
        this.metrics = response.data
        return this.metrics
      } catch (error) {
        console.error('Error fetching metrics:', error)
        throw error
      }
    }
  }
})