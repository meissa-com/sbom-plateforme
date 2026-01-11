<script setup>
import { ref, reactive } from 'vue'
import api from '../services/api'

// State
const activeTab = ref('scanner') // 'scanner' | 'upload'
const loading = ref(false)
const error = ref(null)
const scanResult = ref(null)

// Scanner Form
const scanForm = reactive({
  target: '',
  target_type: 'docker', // docker | git
  project_name: ''
})

// Upload Form
const fileInput = ref(null)
const selectedFiles = ref([])

const handleFileChange = (event) => {
  selectedFiles.value = Array.from(event.target.files)
}

const submitScan = async () => {
  if (!scanForm.target) return
  
  loading.value = true
  error.value = null
  scanResult.value = null
  
  try {
    const formData = new FormData()
    formData.append('target', scanForm.target)
    formData.append('target_type', scanForm.target_type)
    if (scanForm.project_name) {
      formData.append('project_name', scanForm.project_name)
    }
    
    const response = await api.scanTarget(formData)
    scanResult.value = response.data
  } catch (err) {
    error.value = err.response?.data?.detail || 'Scan failed'
    console.error(err)
  } finally {
    loading.value = false
  }
}

const submitUpload = async () => {
  // Using upload_directory endpoint for richer results
  if (selectedFiles.value.length === 0) return
  
  loading.value = true
  error.value = null
  scanResult.value = null
  
  try {
    const formData = new FormData()
    // The backend expects 'files' as list
    selectedFiles.value.forEach(file => {
      formData.append('files', file)
    })
    
    // We access the endpoint directly via axios for directory upload specific needs if api.js doesn't cover it perfectly
    // or assume api.js can be updated to specific call. 
    // Let's use a direct axios call helper if needed or update api.js.
    // I will use apiClient from api.js but I need to expose it or add a method.
    // I'll add a method `uploadDirectory` implementation here properly or in api.js?
    // I'll use the api.uploadFile for now but it sends 'file' key. 
    // Backend 'upload_directory' expects 'files'.
    // I should probably fix api.js first or handle it here.
    // I'll make a custom request here or assume I'll fix api.js.
    // Let's rely on api.js. I'll update api.js in a moment.
    // Assume api.uploadDirectory(files) exists.
    
    // Wait, I haven't added `uploadDirectory` to api.js. I added `uploadFile`.
    // I will update api.js later or now? 
    // I can just import axios and do it here for speed.
    // But better to update api.js.
    // I'll try to stick to what I have or patch api.js.
    // Let's use axios directly here for the specific upload call to avoid context switch.
    
    // Actually, I'll just use api.uploadFile for single files if user selects one. 
    // But I want full analysis.
    // Let's call /api/upload/directory.
    
    // Reuse api.js client if possible?
    // I'll import apiClient from api.js if I exported it? I didn't export it.
    // I exported default object.
    
    // I will define `uploadFiles` helper here for now.
    // Or I'll update api.js. Updating api.js is cleaner.
    // I'll proceed assuming I'll update api.js after this file.
    
    const response = await api.uploadDirectory(selectedFiles.value)
    scanResult.value = response.data
    
  } catch (err) {
    error.value = err.response?.data?.detail || 'Upload failed'
    console.error(err)
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="scan-page">
    <div class="card scan-card">
      <div class="tabs">
        <button 
          class="tab-btn" 
          :class="{ active: activeTab === 'scanner' }"
          @click="activeTab = 'scanner'"
        >
          <i class="fas fa-search"></i> Scanner
        </button>
        <button 
          class="tab-btn" 
          :class="{ active: activeTab === 'upload' }"
          @click="activeTab = 'upload'"
        >
          <i class="fas fa-upload"></i> Upload
        </button>
      </div>

      <div class="tab-content">
        <!-- Scanner Tab -->
        <form v-if="activeTab === 'scanner'" @submit.prevent="submitScan" class="scan-form">
          <div class="form-group">
            <label>Target Type</label>
            <div class="type-selector">
              <label class="radio-card" :class="{ active: scanForm.target_type === 'docker' }">
                <input type="radio" v-model="scanForm.target_type" value="docker">
                <i class="fab fa-docker"></i>
                <span>Docker Image</span>
              </label>
              <label class="radio-card" :class="{ active: scanForm.target_type === 'git' }">
                <input type="radio" v-model="scanForm.target_type" value="git">
                <i class="fab fa-git-alt"></i>
                <span>Git Repository</span>
              </label>
            </div>
          </div>

          <div class="form-group">
            <label>Target (Image Name or Git URL)</label>
            <input 
              v-model="scanForm.target" 
              type="text" 
              class="input" 
              :placeholder="scanForm.target_type === 'docker' ? 'e.g., nginx:latest' : 'e.g., https://github.com/user/repo'"
              required
            >
          </div>

          <div class="form-group">
            <label>Project Name (Optional)</label>
            <input v-model="scanForm.project_name" type="text" class="input" placeholder="Save scan as...">
          </div>

          <button type="submit" class="btn btn-primary submit-btn" :disabled="loading">
            <span v-if="loading"><i class="fas fa-spinner fa-spin"></i> Scanning...</span>
            <span v-else>Start Scan</span>
          </button>
        </form>

        <!-- Upload Tab -->
        <form v-else @submit.prevent="submitUpload" class="upload-form">
          <div class="file-drop-area">
            <input 
              type="file" 
              ref="fileInput" 
              @change="handleFileChange" 
              multiple 
              class="file-input"
            >
            <div class="drop-content">
              <i class="fas fa-cloud-upload-alt"></i>
              <p>Drag files here or click to select</p>
              <span class="file-info" v-if="selectedFiles.length">
                {{ selectedFiles.length }} file(s) selected
              </span>
            </div>
          </div>
          
          <button type="submit" class="btn btn-primary submit-btn" :disabled="loading || selectedFiles.length === 0">
            <span v-if="loading"><i class="fas fa-spinner fa-spin"></i> Analyzing...</span>
            <span v-else>Analyze Files</span>
          </button>
        </form>
      </div>
    </div>

    <!-- Error -->
    <div v-if="error" class="error-alert">
      <i class="fas fa-exclamation-circle"></i> {{ error }}
    </div>

    <!-- Results -->
    <div v-if="scanResult" class="results-section">
      <div class="results-header">
        <h2>Scan Results</h2>
        <div class="badge" :class="scanResult.risk_analysis.risk_level.toLowerCase()">
          {{ scanResult.risk_analysis.risk_level }} Risk
        </div>
      </div>

      <!-- Quick Metrics -->
      <div class="metrics-grid">
        <div class="metric-card">
          <h4>Score</h4>
          <div class="metric-value">{{ scanResult.risk_analysis.overall_score }}</div>
        </div>
        <div class="metric-card">
          <h4>Vulnerabilities</h4>
          <div class="metric-value">{{ scanResult.vulnerability_analysis.total_vulnerabilities }}</div>
        </div>
        <div class="metric-card">
          <h4>Components</h4>
          <div class="metric-value">{{ scanResult.sbom_metrics.total_components }}</div>
        </div>
      </div>

      <!-- ISO 27001 Business Impact Area -->
      <h3 class="section-title"><i class="fas fa-briefcase"></i> Business Impact Analysis</h3>
      <div class="impact-grid">
        <div class="impact-card financial">
           <div class="impact-icon"><i class="fas fa-euro-sign"></i></div>
           <div class="impact-details">
             <h4>Potential Financial Loss</h4>
             <div class="impact-value">€{{ scanResult.business_impact.financial }}k</div>
             <small>Based on mitigation cost estimates</small>
           </div>
        </div>
        <div class="impact-card reputation">
           <div class="impact-icon"><i class="fas fa-globe"></i></div>
           <div class="impact-details">
             <h4>Reputation Risk</h4>
             <div class="impact-value">{{ scanResult.business_impact.reputation }} pts</div>
             <small>Brand integrity impact score</small>
           </div>
        </div>
      </div>
      
      <!-- Critical Vulns list could go here -->
    </div>
  </div>
</template>

<style scoped>
/* ... existing ... */
.scan-page {
  max-width: 800px;
  margin: 0 auto;
}
/* ... existing tabs and form ... */

/* New Styles for Impact */
.section-title {
  font-size: 1.1rem;
  margin: 2rem 0 1rem;
  color: var(--dark);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.impact-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1rem;
  margin-bottom: 2rem;
}

.impact-card {
  background: white;
  padding: 1.5rem;
  border-radius: var(--radius);
  border: 1px solid var(--border);
  display: flex;
  gap: 1rem;
  align-items: center;
}

.impact-card.financial { border-left: 4px solid #10b981; }
.impact-card.reputation { border-left: 4px solid #3b82f6; }

.impact-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.25rem;
}

.financial .impact-icon { background: #d1fae5; color: #10b981; }
.reputation .impact-icon { background: #dbeafe; color: #3b82f6; }

.impact-value {
  font-size: 1.75rem;
  font-weight: 700;
  color: var(--dark);
}

.metric-card h4, .impact-details h4 {
  color: var(--secondary);
  font-size: 0.875rem;
  margin-bottom: 0.5rem;
}

.scan-card {
  padding: 0;
  overflow: hidden;
}

.tabs {
  display: flex;
  background: #f8fafc;
  border-bottom: 1px solid var(--border);
}

.tab-btn {
  flex: 1;
  padding: 1rem;
  border: none;
  background: transparent;
  font-weight: 600;
  color: var(--secondary);
  border-bottom: 2px solid transparent;
}

.tab-btn.active {
  color: var(--primary);
  border-bottom-color: var(--primary);
  background: white;
}

.tab-content {
  padding: 2rem;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  margin-bottom: 0.5rem;
  font-weight: 500;
  color: var(--dark);
}

.type-selector {
  display: flex;
  gap: 1rem;
}

.radio-card {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.5rem;
  padding: 1rem;
  border: 2px solid var(--border);
  border-radius: var(--radius);
  cursor: pointer;
  transition: all 0.2s;
}

.radio-card:hover {
  border-color: var(--primary-light);
}

.radio-card.active {
  border-color: var(--primary);
  background-color: var(--light);
  color: var(--primary);
}

.radio-card input {
  display: none;
}

.radio-card i {
  font-size: 1.5rem;
}

.submit-btn {
  width: 100%;
  padding: 1rem;
  font-size: 1.1rem;
}

.file-drop-area {
  border: 2px dashed var(--border);
  border-radius: var(--radius);
  padding: 3rem;
  text-align: center;
  position: relative;
  margin-bottom: 1.5rem;
  transition: border-color 0.2s;
}

.file-drop-area:hover {
  border-color: var(--primary);
}

.file-input {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: pointer;
}

.drop-content i {
  font-size: 3rem;
  color: var(--secondary);
  margin-bottom: 1rem;
}

.error-alert {
  margin-top: 1.5rem;
  padding: 1rem;
  background-color: #fef2f2;
  border: 1px solid #fee2e2;
  color: var(--danger);
  border-radius: var(--radius);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.results-section {
  margin-top: 2rem;
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.results-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.badge {
  padding: 0.25rem 0.75rem;
  border-radius: 999px;
  font-size: 0.875rem;
  font-weight: 600;
  text-transform: uppercase;
}
.badge.low { background: #dcfce7; color: #166534; }
.badge.medium { background: #fef9c3; color: #854d0e; }
.badge.high, .badge.critical { background: #fee2e2; color: #991b1b; }

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1rem;
}

.metric-card {
  background: white;
  padding: 1rem;
  border-radius: var(--radius);
  box-shadow: var(--shadow-sm);
  text-align: center;
  border: 1px solid var(--border);
}

.metric-value {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--dark);
}
</style>
