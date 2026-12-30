<script setup>
import { onBeforeUnmount, onMounted, watch } from 'vue';
import { useRoute } from 'vue-router';
import AppHeader from './components/AppHeader.vue';
import AppFooter from './components/AppFooter.vue';
import ToastHost from './components/ToastHost.vue';
import { useAuthStore } from './stores/auth.js';
import { pushToast } from './composables/toast.js';

const route = useRoute();
const auth = useAuthStore();

function handleUnauthorized() {
  if (!auth.token) return;
  auth.logout();
  pushToast('登录状态已过期，请重新登录', 'info');
}

watch(
  () => route.fullPath,
  () => {
    window.scrollTo({ top: 0, behavior: 'auto' });
  },
);

onMounted(() => window.addEventListener('qingliji:unauthorized', handleUnauthorized));
onBeforeUnmount(() => window.removeEventListener('qingliji:unauthorized', handleUnauthorized));
</script>

<template>
  <div class="flex min-h-screen flex-col">
    <AppHeader />
    <main class="flex-1">
      <router-view v-slot="{ Component }">
        <transition name="page" mode="out-in">
          <component :is="Component" :key="route.path" />
        </transition>
      </router-view>
    </main>
    <AppFooter />
    <ToastHost />
  </div>
</template>
