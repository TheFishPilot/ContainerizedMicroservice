<template>
  <div class="home">
    <div class="card">
      <h2>🏠 Welcome to Microservice Demo</h2>
      <p>This application demonstrates a containerized microservice architecture with:</p>
      <ul>
        <li>✅ Frontend (Vue.js)</li>
        <li>✅ Backend (FastAPI)</li>
        <li>✅ Cache Layer (Redis)</li>
        <li>✅ Reverse Proxy (Nginx)</li>
      </ul>
      
      <div class="demo-section">
        <h3>Quick Demo</h3>
        <button @click="testApi" :disabled="loading" class="btn">
          {{ loading ? 'Testing...' : 'Test API Connection' }}
        </button>
        
        <div v-if="apiResult" class="result">
          <h4>API Response:</h4>
          <pre>{{ JSON.stringify(apiResult, null, 2) }}</pre>
        </div>
      </div>
    </div>

    <div class="card">
      <h2>🚀 Architecture Overview</h2>
      <div class="architecture-diagram">
        <div class="component">Nginx (Port 80)</div>
        <div class="arrow">↓</div>
        <div class="components-row">
          <div class="component">Frontend<br>(Port 3000)</div>
          <div class="component">Backend<br>(Port 8000)</div>
        </div>
        <div class="arrow">↓</div>
        <div class="component">Redis (Port 6379)</div>
      </div>
    </div>

    <div class="card">
      <h2>📊 Real-time Statistics</h2>
      <div class="stats-grid">
        <div class="stat-item">
          <h3>{{ stats.uptime }}s</h3>
          <p>Backend Uptime</p>
        </div>
        <div class="stat-item">
          <h3>{{ stats.requests_per_minute }}/min</h3>
          <p>Request Rate</p>
        </div>
        <div class="stat-item">
          <h3>{{ stats.memory_usage }}%</h3>
          <p>Memory Usage</p>
        </div>
        <div class="stat-item">
          <h3>{{ stats.cache_hit_rate }}%</h3>
          <p>Cache Hit Rate</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useHealthStore } from '../stores/health'

const healthStore = useHealthStore()
const loading = ref(false)
const apiResult = ref(null)
const stats = ref({
  uptime: 0,
  requests_per_minute: 0,
  memory_usage: 0,
  cache_hit_rate: 0
})

const testApi = async () => {
  loading.value = true
  try {
    const response = await healthStore.checkHealth()
    apiResult.value = response
  } catch (error) {
    apiResult.value = { error: 'API connection failed' }
  } finally {
    loading.value = false
  }
}

const updateStats = async () => {
  try {
    const metrics = await healthStore.getDetailedMetrics()
    stats.value = metrics
  } catch (error) {
    console.error('Failed to fetch stats:', error)
  }
}

onMounted(() => {
  updateStats()
  setInterval(updateStats, 5000) // Update every 5 seconds
})
</script>

<style scoped>
.demo-section {
  margin: 2rem 0;
}

.result {
  margin-top: 1rem;
  padding: 1rem;
  background: #f3f4f6;
  border-radius: 8px;
}

.result pre {
  white-space: pre-wrap;
  font-size: 0.9rem;
}

.architecture-diagram {
  text-align: center;
  margin: 2rem 0;
}

.component {
  background: #667eea;
  color: white;
  padding: 1rem;
  margin: 0.5rem auto;
  border-radius: 8px;
  max-width: 200px;
  font-weight: 500;
}

.arrow {
  font-size: 2rem;
  color: #764ba2;
  margin: 1rem 0;
}

.components-row {
  display: flex;
  justify-content: center;
  gap: 2rem;
  margin: 0 auto;
  max-width: 500px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-top: 1rem;
}

.stat-item {
  text-align: center;
  padding: 1.5rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 12px;
}

.stat-item h3 {
  font-size: 2rem;
  margin-bottom: 0.5rem;
}

.stat-item p {
  opacity: 0.9;
  font-size: 0.9rem;
}

ul {
  margin: 1rem 0;
  padding-left: 2rem;
}

li {
  margin: 0.5rem 0;
}
</style>