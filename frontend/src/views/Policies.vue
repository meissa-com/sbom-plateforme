<script setup>
import { ref, reactive, onMounted } from 'vue'
import api from '../services/api'
// Standard confirm is safer if dependencies unknown. 
// Using standard confirm.

const policies = ref([])
const stats = ref(null)
const loading = ref(true)

// State for Modal
const showCreateModal = ref(false)
const newPolicy = reactive({
  name: '',
  description: '',
  severity: 'Medium',
  action: 'generate_warning',
  condition: ''
})

const fetchPolicies = async () => {
  try {
    const response = await api.getPolicies()
    policies.value = response.data.policies
    stats.value = {
      count: response.data.count,
      enabled: response.data.enabled_count
    }
  } catch (err) {
    console.error(err)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchPolicies()
})

const getSeverityClass = (severity) => {
  switch (severity?.toLowerCase()) {
    case 'critical': return 'critical'
    case 'high': return 'high'
    case 'medium': return 'medium'
    case 'low': return 'low'
    default: return 'info'
  }
}

const togglePolicy = async (policy) => {
  try {
    const newVal = !policy.enabled;
    // Optimistic update
    policy.enabled = newVal;
    
    await api.updatePolicy(policy.id, { enabled: newVal })
    
    // Refresh stats
    fetchPolicies()
  } catch (error) {
    // Revert on error
    policy.enabled = !policy.enabled;
    alert("Failed to update policy status");
  }
}

const deletePolicy = async (policyId) => {
  if (!confirm("Are you sure you want to delete this policy?")) return;
  
  try {
    await api.deletePolicy(policyId);
    await fetchPolicies();
  } catch (error) {
    alert("Failed to delete policy");
  }
}

const submitPolicy = async () => {
    try {
        await api.createPolicy({
            ...newPolicy,
            id: `policy-${Date.now()}` // Backend will overwrite or use this
        })
        showCreateModal.value = false
        // Reset form
        newPolicy.name = ''
        newPolicy.description = ''
        newPolicy.condition = ''
        
        await fetchPolicies()
    } catch (e) {
        alert("Failed to create policy")
    }
}
</script>

<template>
  <div class="policies-page">
    <!-- Header Stats -->
    <div class="stats-header" v-if="stats">
      <div class="stat-item">
        <span class="label">Total Policies</span>
        <span class="value">{{ stats.count }}</span>
      </div>
      <div class="stat-item">
        <span class="label">Active</span>
        <span class="value active">{{ stats.enabled }}</span>
      </div>
      <!-- Add Policy Button -->
      <div class="stat-actions" style="margin-left: auto; align-self: center;">
        <button class="btn btn-primary" @click="showCreateModal = true">
          <i class="fas fa-plus"></i> New Policy
        </button>
      </div>
    </div>

    <!-- Policy Grid -->
    <div v-if="loading" class="text-center p-8">Loading policies...</div>
    
    <div v-else class="policy-grid">
      <div 
        v-for="policy in policies" 
        :key="policy.id" 
        class="policy-card"
        :class="[getSeverityClass(policy.severity), { disabled: !policy.enabled }]"
      >
        <div class="policy-header">
          <span class="severity-badge" :class="getSeverityClass(policy.severity)">
            {{ policy.severity }}
          </span>
          <div class="actions">
             <button 
               class="icon-btn" 
               @click.stop="togglePolicy(policy)" 
               :title="policy.enabled ? 'Disable' : 'Enable'"
               :class="{ active: policy.enabled }"
             >
               <i class="fas fa-power-off"></i>
             </button>
             <button 
               class="icon-btn delete" 
               @click.stop="deletePolicy(policy.id)"
               title="Delete"
             >
               <i class="fas fa-trash"></i>
             </button>
          </div>
        </div>
        
        <h3 class="policy-name">{{ policy.name }}</h3>
        <p class="policy-desc">{{ policy.description }}</p>
        
        <div class="policy-footer">
          <div class="rule-preview">
            <code>{{ policy.condition }}</code>
          </div>
          <div class="status-text">
            {{ policy.enabled ? 'Active' : 'Disabled' }}
          </div>
        </div>
      </div>
    </div>

    <!-- Create Policy Modal -->
    <div v-if="showCreateModal" class="modal-overlay">
      <div class="modal-content">
        <div class="modal-header">
          <h3>Create New Security Policy</h3>
          <button @click="showCreateModal = false" class="close-btn">&times;</button>
        </div>
        <form @submit.prevent="submitPolicy" class="policy-form">
          <div class="form-group">
            <label>Policy Name</label>
            <input v-model="newPolicy.name" required placeholder="e.g., Block Log4j">
          </div>
          <div class="form-group">
            <label>Description</label>
            <input v-model="newPolicy.description" required placeholder="Description of the policy">
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>Severity</label>
              <select v-model="newPolicy.severity">
                <option>Critical</option>
                <option>High</option>
                <option>Medium</option>
                <option>Low</option>
              </select>
            </div>
            <div class="form-group">
              <label>Action</label>
              <select v-model="newPolicy.action">
                <option value="block_deployment">Block Deployment</option>
                <option value="generate_warning">Generate Warning</option>
                <option value="require_approval">Require Approval</option>
              </select>
            </div>
          </div>
          <div class="form-group">
            <label>Condition</label>
            <input v-model="newPolicy.condition" required placeholder="e.g., cvss_score >= 9.0">
            <small class="hint">Supported: cvss_score, license, severity</small>
          </div>
          <div class="modal-actions">
            <button type="button" @click="showCreateModal = false" class="btn btn-secondary">Cancel</button>
            <button type="submit" class="btn btn-primary">Create Policy</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<style scoped>
.policies-page {
  max-width: 1200px;
  margin: 0 auto;
}

.stats-header {
  display: flex;
  gap: 2rem;
  margin-bottom: 2rem;
  padding: 1.5rem;
  background: white;
  border-radius: var(--radius);
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border);
}

.stat-item {
  display: flex;
  flex-direction: column;
}

.stat-item .label {
  font-size: 0.875rem;
  color: var(--secondary);
}

.stat-item .value {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--dark);
}

.stat-item .value.active {
  color: var(--success);
}

.policy-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 1.5rem;
}

.policy-card {
  background: white;
  padding: 1.5rem;
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
  border-left: 4px solid transparent;
  transition: all 0.2s;
  display: flex;
  flex-direction: column;
}

.policy-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
}

.policy-card.disabled {
  opacity: 0.8;
  background: #f8fafc;
  filter: grayscale(0.8);
}

/* Maintain colored border even when disabled for context */
.policy-card.critical { border-left-color: var(--danger); }
.policy-card.high { border-left-color: var(--warning); }
.policy-card.medium { border-left-color: var(--info); }
.policy-card.low { border-left-color: var(--success); }

.policy-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 1rem;
}

.severity-badge {
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  color: white;
}

.severity-badge.critical { background: var(--danger); }
.severity-badge.high { background: var(--warning); }
.severity-badge.medium { background: var(--info); }
.severity-badge.low { background: var(--success); }

.actions {
  display: flex;
  gap: 0.5rem;
}

.icon-btn {
  background: transparent;
  border: 1px solid var(--border);
  color: var(--secondary);
  width: 32px;
  height: 32px;
  border-radius: 4px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.icon-btn:hover {
  background: var(--light);
  color: var(--dark);
}

.icon-btn.active {
  background: #dcfce7;
  color: var(--success);
  border-color: var(--success);
}

.icon-btn.delete:hover {
  background: #fee2e2;
  color: var(--danger);
  border-color: var(--danger);
}

.policy-name {
  font-size: 1.1rem;
  margin-bottom: 0.5rem;
  color: var(--dark);
}

.policy-desc {
  font-size: 0.9rem;
  color: var(--secondary);
  margin-bottom: 1.5rem;
  flex: 1;
}

.policy-footer {
  margin-top: auto;
  padding-top: 1rem;
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.rule-preview {
  background: #f1f5f9;
  padding: 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  color: #475569;
  font-family: monospace;
}

.status-text {
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--secondary);
}

.policy-card:not(.disabled) .status-text {
  color: var(--success);
}

.text-center { text-align: center; }
.p-8 { padding: 2rem; }

.btn {
  padding: 0.5rem 1rem;
  border-radius: var(--radius);
  cursor: pointer;
  font-weight: 500;
  border: none;
}

.btn-primary {
  background: var(--primary);
  color: white;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.btn-primary:hover {
  background-color: var(--primary-dark);
}

.btn-secondary {
  background: var(--light);
  color: var(--dark);
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  padding: 2rem;
  border-radius: var(--radius);
  width: 100%;
  max-width: 500px;
  box-shadow: var(--shadow-xl);
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
}

.form-group input, .form-group select {
  width: 100%;
  padding: 0.75rem;
  border: 1px solid var(--border);
  border-radius: var(--radius);
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
}

.hint {
  font-size: 0.75rem;
  color: #64748b;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 1rem;
  margin-top: 2rem;
}
</style>
