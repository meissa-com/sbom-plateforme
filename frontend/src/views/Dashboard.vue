<script setup>
import { ref, onMounted } from 'vue'
import api from '../services/api'
import { Chart, registerables } from 'chart.js'
Chart.register(...registerables)

const stats = ref(null)
const loading = ref(true)
const error = ref(null)

const fetchStats = async () => {
  try {
    const response = await api.getStats()
    stats.value = response.data.kpis
    
    // Initialize chart if data exists
    if (stats.value.monthly_trend) {
      setTimeout(() => {
        const ctx = document.getElementById('trendChart')
        if (ctx) {
          // Destroy existing chart if any (though component re-mounts handle this usually)
          const existingChart = Chart.getChart(ctx)
          if (existingChart) existingChart.destroy()
            
          new Chart(ctx, {
            type: 'line',
            data: {
              labels: stats.value.monthly_trend.labels,
              datasets: [{
                label: 'Risk Score Trend',
                data: stats.value.monthly_trend.data,
                borderColor: '#FF6B35',
                tension: 0.4,
                fill: false
              }]
            },
            options: {
              responsive: true,
              maintainAspectRatio: false
            }
          })
        }
      }, 100)
    }
  } catch (err) {
    error.value = 'Failed to load dashboard data'
    console.error(err)
  } finally {
    loading.value = false
  }
}

const triggerSimulation = async () => {
    if(!confirm("Launch Supply Chain Attack Simulation? This will create a critical alert.")) return;
    try {
        await api.simulateAttack()
        fetchStats()
        alert("⚠️ CRITICAL ALERT: Malicious package 'colors-lib-v1.4' detected in Payroll System!\n\nPolicy Violation: Supply Chain Risk Detected.")
    } catch(e) {
        console.error(e)
        alert("Simulation failed")
    }
}

onMounted(() => {
  fetchStats()
})

const getSeverityClass = (score) => {
  if (score >= 9.0) return 'critical'
  if (score >= 7.0) return 'high'
  if (score >= 4.0) return 'medium'
  return 'low'
}
</script>

<template>
  <div class="dashboard">
    <div v-if="loading" class="loading-state">
      <i class="fas fa-spinner fa-spin"></i> Loading dashboard...
    </div>

    <div v-else-if="error" class="error-state">
      {{ error }}
    </div>

    <div v-else class="dashboard-content">
      <!-- Risk Score Card -->
      <div class="kpi-card risk-card" :class="stats.overall_risk.toLowerCase()">
        <div class="icon-wrapper">
          <i class="fas fa-shield-alt"></i>
        </div>
        <div class="card-content">
          <h3>Overall Risk</h3>
          <div class="value">{{ stats.overall_risk }}</div>
          <div class="subtext">Score: {{ stats.risk_score }}/10</div>
        </div>
      </div>

      <!-- Critical Vulnerabilities -->
      <div class="kpi-card danger">
        <div class="icon-wrapper">
          <i class="fas fa-bug"></i>
        </div>
        <div class="card-content">
          <h3>Critical Vulns</h3>
          <div class="value">{{ stats.critical_vulnerabilities }}</div>
          <div class="subtext">Require immediate action</div>
        </div>
      </div>

      <!-- Total Scans -->
      <div class="kpi-card info">
        <div class="icon-wrapper">
          <i class="fas fa-search"></i>
        </div>
        <div class="card-content">
          <h3>Total Scans</h3>
          <div class="value">{{ stats.total_scans }}</div>
          <div class="subtext">Across all projects</div>
        </div>
      </div>

      <!-- Simulation Action -->
      <div class="kpi-card warning is-clickable" @click="triggerSimulation">
        <div class="icon-wrapper">
          <i class="fas fa-biohazard"></i>
        </div>
        <div class="card-content">
          <h3>Supply Chain Sim</h3>
          <div class="value">Test</div>
          <div class="subtext">Simulate Attack</div>
        </div>
      </div>

      <!-- Components -->
      <div class="kpi-card success">
        <div class="icon-wrapper">
          <i class="fas fa-cube"></i>
        </div>
        <div class="card-content">
          <h3>Components</h3>
          <div class="value">{{ stats.total_components }}</div>
          <div class="subtext">Analyzed dependencies</div>
        </div>
      </div>

      <!-- Charts and Analysis Section -->
      <div class="charts-grid">
        <!-- Risk Trend -->
        <div class="kpi-card chart-card">
          <h3>Risk Evolution</h3>
          <div class="chart-container">
            <canvas id="trendChart"></canvas>
          </div>
        </div>

        <!-- Vulnerability Heatmap (Risk Grid) -->
        <div class="kpi-card chart-card">
          <h3>Vulnerability Heatmap</h3>
          <div class="heatmap-container" v-if="stats.top_risks && stats.top_risks.length">
             <div class="heatmap-grid">
                <div 
                  v-for="(risk, i) in stats.top_risks.slice(0, 20)" 
                  :key="i" 
                  class="heatmap-cell"
                  :class="getSeverityClass(risk.score)"
                  :title="`${risk.name}: Score ${risk.score}`"
                >
                  <span class="cell-score">{{ risk.score }}</span>
                </div>
             </div>
             <div class="heatmap-legend">
                <span><span class="dot critical"></span> Critical</span>
                <span><span class="dot high"></span> High</span>
                <span><span class="dot medium"></span> Medium</span>
                <span><span class="dot low"></span> Low</span>
             </div>
          </div>
          <div v-else class="text-center p-4">No risk data available</div>
        </div>

        <!-- Top Critical Components -->
        <div class="kpi-card chart-card wide">
          <h3>Top 5 Critical Components</h3>
          <div class="table-responsive">
            <table class="simple-table" v-if="stats.top_risks">
              <thead>
                <tr>
                  <th>Component</th>
                  <th>Max Risk</th>
                  <th>Vulns</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(risk, i) in stats.top_risks.slice(0, 5)" :key="i">
                  <td>{{ risk.name }}</td>
                  <td><span class="badge critical">{{ risk.score }}</span></td>
                  <td>{{ risk.count || 1 }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dashboard-content {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 1.5rem;
}

.charts-grid {
  grid-column: 1 / -1; 
  display: grid; 
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); 
  gap: 1.5rem; 
  margin-top: 1rem;
}

.kpi-card.wide {
  grid-column: span 2;
}
@media (max-width: 1024px) {
  .kpi-card.wide { grid-column: auto; }
}

.kpi-card {
  background: white;
  padding: 1.5rem;
  border-radius: var(--radius);
  box-shadow: var(--shadow);
  display: flex;
  align-items: center;
  gap: 1.5rem;
  border-left: 4px solid transparent;
  transition: transform 0.2s;
}

.chart-card {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  min-height: 320px;
}

.chart-container {
  height: 250px;
  width: 100%;
}

.kpi-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
}

.kpi-card.risk-card.low { border-color: var(--success); }
.kpi-card.risk-card.medium { border-color: var(--warning); }
.kpi-card.risk-card.high, .kpi-card.risk-card.critical { border-color: var(--danger); }

.kpi-card.danger { border-color: var(--danger); }
.kpi-card.success { border-color: var(--success); }
.kpi-card.info { border-color: var(--info); }

.icon-wrapper {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  background: var(--light);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.75rem;
  color: var(--secondary);
}

.kpi-card.danger .icon-wrapper { background: #fef2f2; color: var(--danger); }
.kpi-card.success .icon-wrapper { background: #f0fdf4; color: var(--success); }
.kpi-card.info .icon-wrapper { background: #eff6ff; color: var(--info); }
.kpi-card.warning { border-color: #f59e0b; }
.kpi-card.warning .icon-wrapper { background: #fffbeb; color: #f59e0b; }

.card-content h3, .chart-card h3 {
  font-size: 0.875rem;
  color: var(--secondary);
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: 0.25rem;
}

.chart-card h3 {
  margin-bottom: 1rem;
}

.value {
  font-size: 2rem;
  font-weight: 700;
  color: var(--dark);
  line-height: 1;
  margin-bottom: 0.25rem;
}

.subtext {
  font-size: 0.875rem;
  color: #94a3b8;
}

.loading-state, .error-state {
  text-align: center;
  padding: 3rem;
  color: var(--secondary);
  font-size: 1.1rem;
}

.error-state {
  color: var(--danger);
}

/* Heatmap Styles */
.heatmap-container {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.heatmap-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(40px, 1fr));
  gap: 4px;
  flex: 1;
  padding: 1rem 0;
}

.heatmap-cell {
  aspect-ratio: 1;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-weight: bold;
  font-size: 0.8rem;
  cursor: help;
  transition: transform 0.2s;
}

.heatmap-cell:hover {
  transform: scale(1.1);
  z-index: 2;
}

.heatmap-cell.critical { background: var(--danger); }
.heatmap-cell.high { background: var(--warning); }
.heatmap-cell.medium { background: var(--info); }
.heatmap-cell.low { background: var(--success); }

.heatmap-legend {
  display: flex;
  gap: 1rem;
  font-size: 0.8rem;
  justify-content: center;
  margin-top: auto;
}

.dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-right: 4px;
}
.dot.critical { background: var(--danger); }
.dot.high { background: var(--warning); }
.dot.medium { background: var(--info); }
.dot.low { background: var(--success); }

/* Table Styles */
.simple-table {
  width: 100%;
  border-collapse: collapse;
}

.simple-table th {
  text-align: left;
  font-size: 0.8rem;
  color: var(--secondary);
  padding-bottom: 0.5rem;
  border-bottom: 1px solid var(--border);
}

.simple-table td {
  padding: 0.75rem 0;
  border-bottom: 1px solid var(--border);
  font-size: 0.9rem;
}

.badge.critical {
  background: var(--danger);
  color: white;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
  font-size: 0.8rem;
  font-weight: bold;
}

.is-clickable { cursor: pointer; }
.is-clickable:hover { background: #fffbeb; }

.d-none { display: none; }
.text-center { text-align: center; }
.p-4 { padding: 1rem; }
</style>
