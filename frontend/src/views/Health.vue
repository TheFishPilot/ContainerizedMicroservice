<template>
  <div class="health">
    <div class="card">
      <h2>🏥 System Health</h2>
      
      <div class="status-overview">
        <div :class="['status-indicator', isHealthy ? 'healthy' : 'unhealthy']">
          <span class="status-dot"></span>
          <span class="status-text">
            System is {{ isHealthy ? 'Healthy' : 'Unhealthy' }}
          </span>
        </div>
      </div>

      <div class="services-grid">
        <div v-for="(status, service) in healthStatus" :key="service" class="service-card">
          <h3>{{ formatServiceName(service) }}</h3>
          <div :class="['service-status', status]">
            <span class="status-icon">{{ getStatusIcon(status) }}</span>
            <span>{{ status }}</span>
          </div>
        </div>
      </div>

      <div class="metrics-section">
        <h3>Performance Metrics</h3>
        <div class="metrics-grid">
          <div class="metric">
            <h4>Uptime</h4>
            <div class="metric-value">{{ metrics.uptime }}s</div>
          </div>
          <div class="metric">
            <h4>Requests/Minute</h4>
            <div class="metric-value">{{ metrics.requests_per_minute }}</div>
          </div>
          <div class="metric">
            <h4>Memory Usage</h4>
            <div class="metric-value">{{ metrics.memory_usage }}%</div>
            <div class="progress-bar">
              <div :style="{ width: metrics.memory_usage + '%' }" class="progress-fill"></div>
            </div>
          </div>
          <div class="metric">
            <h4>Cache Hit Rate</h4>
            <div class="metric-value">{{ metrics.cache_hit_rate }}%</div>
            <div class="progress-bar">
              <div :style="{ width: metrics.cache_hit_rate + '%' }" class="progress-fill success"></div>
            </div>
          </div>
        </div>
      </div>

      <div class="actions">
        <button @click="refreshHealth" :disabled="loading" class="btn">
          {{ loading ? 'Refreshing...' : 'Refresh Status' }}
        </button>
        <button @click="runDiagnostics" :disabled="diagnostics.loading" class="btn btn-secondary">
          {{ diagnostics.loading ? 'Running...' : 'Run Diagnostics' }}
        </button>
      </div>

      <div v-if="diagnostics.results.length > 0" class="diagnostics">
        <h3>Diagnostics Results</h3>
        <div v-for="result in diagnostics.results" :key="result.name" class="diagnostic-item">
          <div :class="['diagnostic-status', result.status]">
            {{ result.status.toUpperCase() }}
          </div>
          <div class="diagnostic-details">
            <h4>{{ result.name }}</h4>
            <p>{{ result.message }}</p>
            <small v-if="result.duration">Duration: {{ result.duration }}ms</small>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useHealthStore } from '../stores/health'

const healthStore = useHealthStore()
const loading = ref(false)
const healthStatus = computed(() => healthStore.status)
const metrics = computed(() => healthStore.metrics)
const isHealthy = computed(() => healthStore.isHealthy)

const diagnostics = ref({
  loading: false,
  results: [] as any[]
})

const refreshHealth = async () => {
  loading.value = true
  try {
    await healthStore.checkHealth()
    await healthStore.getDetailedMetrics()
  } catch (error) {
    console.error('Failed to refresh health:', error)
  } finally {
    loading.value = false
  }
}

const runDiagnostics = async () => {
  diagnostics.value.loading = true
  diagnostics.value.results = []
  
  const tests = [
    {
      name: 'Backend Connectivity',
      test: async () => {
        const start = Date.now()
        await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/health`)
        return { status: 'pass', duration: Date.now() - start }
      }
    },
    {
      name: 'Redis Connection',
      test: async () => {
        const start = Date.now()
        const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/health`)
        const data = await response.json()
        const duration = Date.now() - start
        
        if (data.status?.redis === 'healthy') {
          return { status: 'pass', duration }
        } else {
          return { status: 'fail', message: 'Redis not responding', duration }
        }
      }
    },
    {
      name: 'Memory Check',
      test: async () => {
        const start = Date.now()
        const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/metrics`)
        const data = await response.json()
        const duration = Date.now() - start
        
        if (data.memory_usage < 80) {
          return { status: 'pass', duration }
        } else {
          return { status: 'warn', message: 'High memory usage', duration }
        }
      }
    }
  ]
  
  for (const test of tests) {
    try {
      const result = await test.test()
      diagnostics.value.results.push({
        name: test.name,
        status: result.status,
        message: result.message || 'Test completed successfully',
        duration: result.duration
      })
    } catch (error) {
      diagnostics.value.results.push({
        name: test.name,
        status: 'fail',
        message: error instanceof Error ? error.message : 'Test failed'
      })
    }
  }
  
  diagnostics.value.loading = false
}

const formatServiceName = (service: string) => {
  return service.charAt(0).toUpperCase() + service.slice(1)
}

const getStatusIcon = (status: string) => {
  switch (status) {
    case 'healthy': return '✅'
    case 'unhealthy': return '❌'
    case 'unknown': return '❓'
    default: return '⚠️'
  }
}

onMounted(() => {
  refreshHealth()
  setInterval(refreshHealth, 30000) // Refresh every 30 seconds
})
</script>

<style scoped>
.status-overview {
  text-align: center;
  margin-bottom: 2rem;
}

.status-indicator {
  display: inline-flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem 2rem;
  border-radius: 12px;
  font-weight: 600;
  font-size: 1.1rem;
}

.status-indicator.healthy {
  background: #dcfce7;
  color: #166534;
}

.status-indicator.unhealthy {
  background: #fee2e2;
  color: #dc2626;
}

.status-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: currentColor;
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.services-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.service-card {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
  text-align: center;
}

.service-status {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  margin-top: 1rem;
  padding: 0.5rem;
  border-radius: 6px;
  font-weight: 500;
}

.service-status.healthy {
  background: #dcfce7;
  color: #166534;
}

.service-status.unhealthy {
  background: #fee2e2;
  color: #dc2626;
}

.service-status.unknown {
  background: #fef3c7;
  color: #92400e;
}

.metrics-section {
  margin-bottom: 2rem;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 1rem;
}

.metric {
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.metric h4 {
  margin-bottom: 0.5rem;
  color: #6b7280;
  font-size: 0.9rem;
}

.metric-value {
  font-size: 2rem;
  font-weight: 700;
  color: #111827;
  margin-bottom: 1rem;
}

.progress-bar {
  width: 100%;
  height: 8px;
  background: #e5e7eb;
  border-radius: 4px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  transition: width 0.3s ease;
}

.progress-fill.success {
  background: #22c55e;
}

.progress-fill:not(.success) {
  background: #f59e0b;
}

.actions {
  display: flex;
  gap: 1rem;
  margin-bottom: 2rem;
}

.btn-secondary {
  background: #6b7280;
}

.btn-secondary:hover {
  background: #4b5563;
}

.diagnostics {
  background: #f9fafb;
  padding: 1.5rem;
  border-radius: 8px;
}

.diagnostic-item {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
  padding: 1rem;
  background: white;
  border-radius: 6px;
  margin-bottom: 1rem;
}

.diagnostic-status {
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
  min-width: 50px;
  text-align: center;
}

.diagnostic-status.pass {
  background: #dcfce7;
  color: #166534;
}

.diagnostic-status.fail {
  background: #fee2e2;
  color: #dc2626;
}

.diagnostic-status.warn {
  background: #fef3c7;
  color: #92400e;
}

.diagnostic-details h4 {
  margin-bottom: 0.5rem;
  color: #111827;
}

.diagnostic-details p {
  margin-bottom: 0.5rem;
  color: #6b7280;
}

.diagnostic-details small {
  color: #9ca3af;
}
</style>