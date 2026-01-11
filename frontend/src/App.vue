<script setup>
import { ref, watch, computed } from 'vue'
import { RouterLink, RouterView, useRoute, useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'

const sidebarOpen = ref(true)
const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()

// Only show layout elements if not on public pages (like login)
const showLayout = computed(() => !route.meta.public && authStore.isAuthenticated())

const toggleSidebar = () => {
  sidebarOpen.value = !sidebarOpen.value
}

const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}
</script>

<template>
  <div class="layout">
    <!-- Sidebar -->
    <aside v-if="showLayout" class="sidebar" :class="{ 'collapsed': !sidebarOpen }">
      <div class="logo-container">
        <i class="fas fa-shield-alt logo-icon"></i>
        <span class="logo-text" v-if="sidebarOpen">SBOM Platform</span>
      </div>
      
      <nav class="nav">
        <RouterLink to="/" class="nav-item" active-class="active">
          <i class="fas fa-chart-line"></i>
          <span v-if="sidebarOpen">Dashboard</span>
        </RouterLink>
        
        <RouterLink to="/scan" class="nav-item" active-class="active">
          <i class="fas fa-search"></i>
          <span v-if="sidebarOpen">New Scan</span>
        </RouterLink>
        
        <RouterLink to="/history" class="nav-item" active-class="active">
          <i class="fas fa-history"></i>
          <span v-if="sidebarOpen">Scan History</span>
        </RouterLink>
        
        <RouterLink to="/policies" class="nav-item" active-class="active">
          <i class="fas fa-gavel"></i>
          <span v-if="sidebarOpen">Policies</span>
        </RouterLink>
      </nav>
      
      <div class="sidebar-footer">
        <button @click="toggleSidebar" class="toggle-btn">
          <i :class="sidebarOpen ? 'fas fa-chevron-left' : 'fas fa-chevron-right'"></i>
        </button>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="main-content" :class="{ 'no-sidebar': !showLayout }">
      <header v-if="showLayout" class="header">
        <div class="header-left">
          <h2 class="page-title">{{ route.name ? route.name.charAt(0).toUpperCase() + route.name.slice(1) : '' }}</h2>
        </div>
        <div class="header-right">
          <div class="user-profile">
            <span class="user-name">{{ authStore.username || 'Admin' }}</span>
            <div class="avatar">{{ (authStore.username || 'A').charAt(0).toUpperCase() }}</div>
            <button @click="handleLogout" class="logout-btn" title="Logout">
              <i class="fas fa-sign-out-alt"></i>
            </button>
          </div>
        </div>
      </header>

      <div class="content">
        <RouterView v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </RouterView>
      </div>
    </main>
  </div>
</template>

<style scoped>
.layout {
  display: flex;
  min-height: 100vh;
}

.sidebar {
  width: 260px;
  background-color: var(--dark);
  color: #94a3b8;
  display: flex;
  flex-direction: column;
  transition: width 0.3s ease;
  flex-shrink: 0;
}

.sidebar.collapsed {
  width: 70px;
}

.logo-container {
  height: 64px;
  display: flex;
  align-items: center;
  padding: 0 1.5rem;
  color: white;
  gap: 1rem;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo-icon {
  font-size: 1.5rem;
  color: var(--primary);
}

.logo-text {
  font-weight: 700;
  font-size: 1.1rem;
  white-space: nowrap;
}

.nav {
  padding: 1.5rem 1rem;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.75rem 1rem;
  border-radius: var(--radius);
  color: inherit;
  transition: all 0.2s;
  white-space: nowrap;
  overflow: hidden;
}

.nav-item:hover {
  background-color: rgba(255, 255, 255, 0.05);
  color: white;
}

.nav-item.active {
  background-color: var(--primary);
  color: white;
}

.nav-item i {
  width: 24px;
  text-align: center;
  font-size: 1.1rem;
}

.sidebar-footer {
  padding: 1rem;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  display: flex;
  justify-content: flex-end;
}

.toggle-btn {
  background: transparent;
  border: none;
  color: inherit;
  padding: 0.5rem;
  border-radius: var(--radius);
}

.toggle-btn:hover {
  background-color: rgba(255, 255, 255, 0.1);
  color: white;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  background-color: #f1f5f9;
}

.header {
  height: 64px;
  background-color: var(--surface);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 2rem;
}

.page-title {
  font-size: 1.25rem;
  font-weight: 600;
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.user-name {
  font-weight: 500;
}

.avatar {
  width: 40px;
  height: 40px;
  background-color: var(--primary);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 0.875rem;
}

.logout-btn {
  background: transparent;
  border: none;
  color: var(--secondary);
  font-size: 1.2rem;
  padding: 0.5rem;
  transition: color 0.2s;
}

.logout-btn:hover {
  color: var(--danger);
}

.content {
  flex: 1;
  padding: 2rem;
  overflow-y: auto;
}
</style>
