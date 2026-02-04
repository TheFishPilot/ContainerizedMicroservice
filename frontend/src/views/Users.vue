<template>
  <div class="users">
    <div class="card">
      <div class="header-actions">
        <h2>👥 Users Management</h2>
        <button @click="loadUsers" :disabled="loading" class="btn">
          {{ loading ? 'Loading...' : 'Refresh' }}
        </button>
      </div>

      <div v-if="error" class="error">
        <p>❌ {{ error }}</p>
        <button @click="clearError" class="btn btn-secondary">Dismiss</button>
      </div>

      <div class="user-form">
        <h3>Add New User</h3>
        <form @submit.prevent="createUser">
          <div class="form-row">
            <input v-model="newUser.name" placeholder="Name" required class="form-input" />
            <input v-model="newUser.email" type="email" placeholder="Email" required class="form-input" />
            <select v-model="newUser.status" class="form-input">
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
            </select>
            <button type="submit" :disabled="creating" class="btn">
              {{ creating ? 'Creating...' : 'Add User' }}
            </button>
          </div>
        </form>
      </div>

      <div class="stats">
        <div class="stat">Total Users: {{ stats.total }}</div>
        <div class="stat">Active Users: {{ stats.active }}</div>
        <div class="stat">New Today: {{ stats.newToday }}</div>
      </div>

      <div v-if="loading && users.length === 0" class="loading">
        <div class="spinner"></div>
        <p>Loading users...</p>
      </div>

      <div v-if="!loading && users.length === 0" class="empty-state">
        <p>No users found. Click "Refresh" to load users.</p>
      </div>

      <div v-if="users.length > 0" class="user-list">
        <div v-for="user in users" :key="user.id" class="user-card">
          <div class="user-info">
            <h4>{{ user.name }}</h4>
            <p>{{ user.email }}</p>
            <span :class="['status-badge', user.status]">{{ user.status }}</span>
          </div>
          <div class="user-actions">
            <button @click="editUser(user)" class="btn btn-small">Edit</button>
            <button @click="deleteUserConfirm(user)" class="btn btn-danger btn-small">Delete</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useUserStore } from '../stores/users'

const userStore = useUserStore()
const { users, loading, error, stats } = userStore

const newUser = ref({
  name: '',
  email: '',
  status: 'active'
})

const creating = ref(false)

const loadUsers = async () => {
  await userStore.fetchUsers()
}

const createUser = async () => {
  creating.value = true
  try {
    await userStore.createUser(newUser.value)
    newUser.value = { name: '', email: '', status: 'active' }
  } finally {
    creating.value = false
  }
}

const editUser = (user: any) => {
  const newName = prompt('Edit name:', user.name)
  if (newName && newName !== user.name) {
    userStore.updateUser(user.id, { ...user, name: newName })
  }
}

const deleteUserConfirm = (user: any) => {
  if (confirm(`Are you sure you want to delete ${user.name}?`)) {
    userStore.deleteUser(user.id)
  }
}

const clearError = () => {
  userStore.clearError()
}

onMounted(() => {
  loadUsers()
})
</script>

<style scoped>
.header-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.error {
  background: #fee2e2;
  color: #dc2626;
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 1rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.user-form {
  background: #f9fafb;
  padding: 1.5rem;
  border-radius: 8px;
  margin-bottom: 2rem;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr auto auto;
  gap: 1rem;
  align-items: center;
}

.form-input {
  padding: 0.75rem;
  border: 1px solid #d1d5db;
  border-radius: 6px;
  font-size: 1rem;
}

.stats {
  display: flex;
  gap: 2rem;
  margin-bottom: 2rem;
}

.stat {
  background: #f0f9ff;
  padding: 1rem 1.5rem;
  border-radius: 8px;
  font-weight: 500;
  color: #0369a1;
}

.user-list {
  display: grid;
  gap: 1rem;
}

.user-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  padding: 1.5rem;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
}

.user-info h4 {
  margin-bottom: 0.5rem;
  color: #111827;
}

.user-info p {
  color: #6b7280;
  margin-bottom: 0.5rem;
}

.status-badge {
  padding: 0.25rem 0.75rem;
  border-radius: 12px;
  font-size: 0.875rem;
  font-weight: 500;
}

.status-badge.active {
  background: #dcfce7;
  color: #166534;
}

.status-badge.inactive {
  background: #fee2e2;
  color: #dc2626;
}

.user-actions {
  display: flex;
  gap: 0.5rem;
}

.btn-small {
  padding: 0.5rem 1rem;
  font-size: 0.875rem;
}

.btn-danger {
  background: #dc2626;
}

.btn-danger:hover {
  background: #b91c1c;
}

.empty-state {
  text-align: center;
  padding: 3rem;
  color: #6b7280;
}

@media (max-width: 768px) {
  .form-row {
    grid-template-columns: 1fr;
    gap: 1rem;
  }
  
  .user-card {
    flex-direction: column;
    align-items: flex-start;
    gap: 1rem;
  }
  
  .stats {
    flex-direction: column;
    gap: 1rem;
  }
}
</style>