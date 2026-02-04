<template>
  <div id="app">
    <header class="header">
      <h1>🚀 Microservice Demo</h1>
      <nav>
        <router-link to="/" class="nav-link">Home</router-link>
        <router-link to="/users" class="nav-link">Users</router-link>
        <router-link to="/health" class="nav-link">Health</router-link>
      </nav>
    </header>

    <main class="main">
      <router-view />
    </main>

    <footer class="footer">
      <p>Containerized Microservice Application</p>
      <div class="status">
        <span class="status-item">
          Backend: <span :class="{'status-success': backendStatus, 'status-error': !backendStatus}">
            {{ backendStatus ? 'Connected' : 'Disconnected' }}
          </span>
        </span>
        <span class="status-item">
          Cache: <span :class="{'status-success': cacheStatus, 'status-error': !cacheStatus}">
            {{ cacheStatus ? 'Connected' : 'Disconnected' }}
          </span>
        </span>
      </div>
    </footer>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useHealthStore } from './stores/health'

const healthStore = useHealthStore()
const backendStatus = ref(true)
const cacheStatus = ref(true)

let healthInterval: number

const checkHealth = async () => {
  try {
    const health = await healthStore.checkHealth()
    backendStatus.value = health.backend === 'healthy'
    cacheStatus.value = health.redis === 'healthy'
  } catch (error) {
    backendStatus.value = false
    cacheStatus.value = false
  }
}

onMounted(() => {
  checkHealth()
  healthInterval = setInterval(checkHealth, 10000) // Check every 10 seconds
})

onUnmounted(() => {
  if (healthInterval) {
    clearInterval(healthInterval)
  }
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  line-height: 1.6;
  color: #333;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  min-height: 100vh;
}

#app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  padding: 1rem 2rem;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
}

.header h1 {
  color: #764ba2;
  margin-bottom: 1rem;
}

.header nav {
  display: flex;
  gap: 2rem;
}

.nav-link {
  color: #667eea;
  text-decoration: none;
  font-weight: 500;
  padding: 0.5rem 1rem;
  border-radius: 8px;
  transition: all 0.3s ease;
}

.nav-link:hover,
.nav-link.router-link-active {
  background: #667eea;
  color: white;
}

.main {
  flex: 1;
  padding: 2rem;
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}

.footer {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  padding: 1rem 2rem;
  text-align: center;
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.1);
}

.status {
  margin-top: 1rem;
  display: flex;
  justify-content: center;
  gap: 2rem;
}

.status-item {
  font-size: 0.9rem;
}

.status-success {
  color: #22c55e;
  font-weight: 600;
}

.status-error {
  color: #ef4444;
  font-weight: 600;
}

/* Card styles for content */
.card {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  padding: 2rem;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  margin-bottom: 2rem;
}

.btn {
  background: #667eea;
  color: white;
  border: none;
  padding: 0.75rem 1.5rem;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s ease;
}

.btn:hover {
  background: #764ba2;
  transform: translateY(-2px);
}

.btn:disabled {
  background: #9ca3af;
  cursor: not-allowed;
  transform: none;
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 2rem;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #e5e7eb;
  border-top: 4px solid #667eea;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}
</style>