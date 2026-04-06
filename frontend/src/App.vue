<script setup lang="ts">
// Main layout component
</script>

<template>
  <nav class="navbar">
    <router-link to="/" class="logo">🦅 HawkFeedAI</router-link>
    <div class="nav-links">
      <router-link to="/" class="nav-link">Dashboard</router-link>
      <router-link to="/reports" class="nav-link">Reports</router-link>
      <router-link to="/trends" class="nav-link">Live Trends</router-link>
    </div>
  </nav>

  <main class="main-content">
    <!-- Router View with transition -->
    <router-view v-slot="{ Component }">
      <transition name="fade" mode="out-in">
        <component :is="Component" />
      </transition>
    </router-view>
  </main>
</template>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease, transform 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(10px);
}
</style>
