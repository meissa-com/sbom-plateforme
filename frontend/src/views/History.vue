<script setup>
import { ref, onMounted } from 'vue'
import api from '../services/api'

const history = ref([])
const loading = ref(true)

const fetchHistory = async () => {
  try {
    const response = await api.getHistory(20)
    history.value = response.data
  } catch (err) {
    console.error(err)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchHistory()
})

const formatDate = (dateString) => {
  return new Date(dateString).toLocaleDateString() + ' ' + new Date(dateString).toLocaleTimeString()
}
</script>

<template>
  <div class="history-page">
    <div class="card">
      <div class="card-header">
        <h3>Recent Scans</h3>
      </div>
      
      <div class="table-container">
        <table class="table">
          <thead>
            <tr>
              <th>Date</th>
              <th>Project / Target</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="4" class="text-center">Loading history...</td>
            </tr>
            <tr v-else-if="history.length === 0">
              <td colspan="4" class="text-center">No scans found</td>
            </tr>
            <tr v-else v-for="scan in history" :key="scan.id">
              <td>{{ formatDate(scan.scan_date) }}</td>
              <td>{{ scan.project_name || 'Unnamed' }}</td>
              <td>
                <span class="status-badge" :class="scan.status.toLowerCase()">
                  {{ scan.status }}
                </span>
              </td>
              <td>
                <RouterLink :to="{ name: 'scan-details', params: { id: scan.id } }" class="btn btn-sm">
                  View Report
                </RouterLink>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<style scoped>
.card-header {
  margin-bottom: 1.5rem;
}

.table-container {
  overflow-x: auto;
}

.table {
  width: 100%;
  border-collapse: collapse;
}

.table th, .table td {
  padding: 1rem;
  text-align: left;
  border-bottom: 1px solid var(--border);
}

.table th {
  font-weight: 600;
  color: var(--secondary);
  background: var(--light);
}

.status-badge {
  padding: 0.25rem 0.5rem;
  border-radius: 9999px;
  font-size: 0.75rem;
  font-weight: 600;
  text-transform: uppercase;
}

.status-badge.completed { background-color: #dcfce7; color: #166534; }
.status-badge.failed { background-color: #fee2e2; color: #991b1b; }
.status-badge.running { background-color: #e0f2fe; color: #075985; }

.btn-sm {
  padding: 0.25rem 0.5rem;
  font-size: 0.875rem;
  background: white;
  border: 1px solid var(--border);
}

.btn-sm:hover {
  border-color: var(--primary);
  color: var(--primary);
}

.text-center {
  text-align: center;
  color: var(--secondary);
}
</style>
