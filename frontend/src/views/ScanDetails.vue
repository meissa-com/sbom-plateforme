<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../services/api'

const route = useRoute()
const scan = ref(null)
const loading = ref(true)
const error = ref(null)
const activeTab = ref('vulnerabilities')

onMounted(async () => {
  try {
    const response = await api.getScan(route.params.id)
    scan.value = response.data
  } catch (err) {
    error.value = "Failed to load scan details. The scan might not exist or backend is unavailable."
    console.error(err)
  } finally {
    loading.value = false
  }
})

const getSeverityClass = (severity) => {
  // Handle inconsistent casing or missing severity
  const sev = (severity || 'Low').toLowerCase()
  return sev
}
</script>

<template>
  <div class="scan-details-page">
    <div v-if="loading" class="text-center p-8">
      <i class="fas fa-spinner fa-spin"></i> Loading report...
    </div>

    <div v-else-if="error" class="error-alert">
      {{ error }}
    </div>

    <div v-else class="details-container">
      <!-- Header -->
      <div class="report-header">
        <div class="header-content">
          <div class="target-info">
            <span class="target-type-badge">{{ scan.scan_summary.target_type }}</span>
            <h1>{{ scan.scan_summary.target }}</h1>
          </div>
          <div class="meta-info">
            <span>Scan ID: #{{ scan.scan_summary.id }}</span>
            <span>Date: {{ new Date(scan.scan_summary.timestamp).toLocaleString() }}</span>
          </div>
        </div>
        
        <div class="risk-summary" :class="scan.risk_analysis.risk_level.toLowerCase()">
          <div class="risk-score">{{ scan.risk_analysis.overall_score }}</div>
          <div class="risk-label">{{ scan.risk_analysis.risk_level }} Risk</div>
        </div>
      </div>

      <!-- Metrics Summary -->
      <div class="metrics-grid">
        <div class="metric-card">
          <div class="metric-label">Vulnerabilities</div>
          <div class="metric-val">{{ scan.vulnerability_analysis.total_vulnerabilities }}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Components</div>
          <div class="metric-val">{{ scan.sbom_metrics.total_components }}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Avg CVSS</div>
          <div class="metric-val">{{ scan.vulnerability_analysis.cvss_average.toFixed(1) }}</div>
        </div>
        <div class="metric-card">
          <div class="metric-label">Licenses</div>
          <div class="metric-val">{{ scan.sbom_metrics.licenses_count || 'N/A' }}</div>
        </div>
      </div>

      <!-- Tabs -->
      <div class="tabs">
        <button 
          class="tab-btn" 
          :class="{ active: activeTab === 'vulnerabilities' }"
          @click="activeTab = 'vulnerabilities'"
        >
          Vulnerabilities
        </button>
        <button 
          class="tab-btn" 
          :class="{ active: activeTab === 'components' }"
          @click="activeTab = 'components'"
        >
          Components (SBOM)
        </button>
      </div>

      <!-- Content -->
      <div class="tab-content card">
        <!-- Vulnerabilities List -->
        <div v-if="activeTab === 'vulnerabilities'" class="vuln-list">
          <div v-if="scan.vulnerabilities.length === 0" class="empty-state">
            <i class="fas fa-check-circle"></i> No vulnerabilities found!
          </div>
          
          <div v-else v-for="(vuln, index) in scan.vulnerabilities" :key="index" class="vuln-item">
            <div class="vuln-severity" :class="getSeverityClass(vuln.severity || vuln.Severity)">
              {{ vuln.severity || vuln.Severity || 'Unknown' }}
            </div>
            <div class="vuln-info">
              <h4>{{ vuln.id || vuln.VulnerabilityID }}</h4>
              <p class="pkg-name">Package: {{ vuln.pkg_name || vuln.PkgName }} ({{ vuln.installed_version || vuln.InstalledVersion }})</p>
              <p class="description">{{ vuln.description || vuln.Description || 'No description available' }}</p>
            </div>
            <div class="vuln-score" v-if="vuln.cvss || vuln.CVSS">
              CVSS: {{ (vuln.cvss || vuln.CVSS).toFixed(1) }}
            </div>
          </div>
        </div>

        <!-- Components List -->
        <div v-if="activeTab === 'components'" class="component-list">
          <table class="table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Version</th>
                <th>Type</th>
                <th>License</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(comp, index) in scan.components" :key="index">
                <td>{{ comp.name }}</td>
                <td>{{ comp.version }}</td>
                <td>{{ comp.type }}</td>
                <td>{{ comp.licenses && comp.licenses.length ? comp.licenses[0].license.id : 'Unknown' }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    
    </div>
  </div>
</template>

<style scoped>
.scan-details-page {
  max-width: 1000px;
  margin: 0 auto;
}

.report-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  background: white;
  padding: 2rem;
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  border: 1px solid var(--border);
}

.target-type-badge {
  background: var(--light);
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  text-transform: uppercase;
  font-weight: 700;
  color: var(--secondary);
  display: inline-block;
  margin-bottom: 0.5rem;
}

.header-content h1 {
  font-size: 1.5rem;
  margin-bottom: 0.5rem;
}

.meta-info {
  color: var(--secondary);
  font-size: 0.9rem;
  display: flex;
  gap: 1rem;
}

.risk-summary {
  text-align: center;
  padding: 1rem 2rem;
  border-radius: var(--radius);
  color: white;
}

.risk-summary.low { background: var(--success); }
.risk-summary.medium { background: var(--warning); }
.risk-summary.high, .risk-summary.critical { background: var(--danger); }

.risk-score {
  font-size: 2.5rem;
  font-weight: 800;
  line-height: 1;
}

.risk-label {
  font-weight: 600;
  text-transform: uppercase;
  margin-top: 0.25rem;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 1rem;
  margin-bottom: 2rem;
}

.metric-card {
  background: white;
  padding: 1.5rem;
  border-radius: var(--radius);
  box-shadow: var(--shadow-sm);
  text-align: center;
  border: 1px solid var(--border);
}

.metric-label {
  color: var(--secondary);
  font-size: 0.875rem;
  margin-bottom: 0.5rem;
}

.metric-val {
  font-size: 1.5rem;
  font-weight: 700;
  color: var(--dark);
}

.tabs {
  display: flex;
  gap: 1rem;
  margin-bottom: 1rem;
}

.tab-btn {
  padding: 0.75rem 1.5rem;
  background: white;
  border: 1px solid var(--border);
  border-radius: var(--radius);
  font-weight: 500;
  color: var(--secondary);
  cursor: pointer;
}

.tab-btn.active {
  background: var(--primary);
  color: white;
  border-color: var(--primary);
}

.vuln-item {
  display: flex;
  gap: 1rem;
  padding: 1.5rem;
  border-bottom: 1px solid var(--border);
  align-items: flex-start;
}

.vuln-item:last-child {
  border-bottom: none;
}

.vuln-severity {
  padding: 0.25rem 0.75rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  color: white;
  min-width: 80px;
  text-align: center;
}

.vuln-severity.critical { background: var(--danger); }
.vuln-severity.high { background: var(--warning); }
.vuln-severity.medium { background: var(--info); }
.vuln-severity.low { background: var(--success); }
.vuln-severity.unknown { background: var(--secondary); }

.vuln-info {
  flex: 1;
}

.vuln-info h4 {
  margin-bottom: 0.25rem;
}

.pkg-name {
  font-family: monospace;
  color: var(--secondary);
  font-size: 0.9rem;
  margin-bottom: 0.5rem;
}

.description {
  font-size: 0.95rem;
  color: #475569;
  line-height: 1.5;
}

.vuln-score {
  font-weight: 700;
  color: var(--secondary);
  white-space: nowrap;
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
  background: var(--light);
}

.empty-state {
  padding: 3rem;
  text-align: center;
  color: var(--success);
  font-size: 1.2rem;
}

.error-alert {
  padding: 1rem;
  background: #fee2e2;
  color: #991b1b;
  border-radius: var(--radius);
  text-align: center;
}
</style>
