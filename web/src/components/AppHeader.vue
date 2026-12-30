<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import BrandMark from './BrandMark.vue';
import { useAuthStore } from '../stores/auth.js';
import { pushToast } from '../composables/toast.js';

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();

const mobileOpen = ref(false);
const userMenuOpen = ref(false);
const userMenuRef = ref(null);

const navItems = computed(() => {
  const items = [
    { name: 'home', to: '/', label: '首页' },
    { name: 'market', to: '/market', label: '闲置集市' },
    { name: 'publish', to: '/publish', label: '发布闲置' },
  ];
  if (auth.isAdmin) items.push({ name: 'admin', to: '/admin', label: '运营看板' });
  return items;
});

function isActive(name) {
  if (name === 'home') return route.name === 'home';
  if (name === 'market') return route.name === 'market' || route.name === 'item';
  return route.name === name;
}

function closeMenus() {
  mobileOpen.value = false;
  userMenuOpen.value = false;
}

function logout() {
  auth.logout();
  closeMenus();
  pushToast('已退出登录，欢迎下次再来', 'info');
  router.push('/');
}

function onDocumentClick(event) {
  if (userMenuRef.value && !userMenuRef.value.contains(event.target)) {
    userMenuOpen.value = false;
  }
}

watch(
  () => route.fullPath,
  () => closeMenus(),
);

onMounted(() => document.addEventListener('click', onDocumentClick));
onBeforeUnmount(() => document.removeEventListener('click', onDocumentClick));
</script>

<template>
  <header class="sticky top-0 z-40 border-b border-ink/5 bg-cream/85 backdrop-blur-xl">
    <div class="container-page flex h-16 items-center justify-between gap-4">
      <RouterLink to="/" class="flex items-center gap-2.5" @click="closeMenus">
        <BrandMark :size="40" class="shrink-0" />
        <span class="leading-none">
          <span class="block font-display text-xl font-bold tracking-wide text-ink">青鲤集</span>
          <span class="mt-1 hidden text-[10px] font-semibold uppercase tracking-[0.2em] text-jade/60 sm:block">
            Qingli Market
          </span>
        </span>
      </RouterLink>

      <nav class="hidden items-center gap-1 md:flex">
        <RouterLink
          v-for="item in navItems"
          :key="item.name"
          :to="item.to"
          class="rounded-full px-4 py-2 text-sm font-medium transition"
          :class="
            isActive(item.name)
              ? 'bg-jade/10 text-jade'
              : 'text-ink-soft hover:bg-jade/5 hover:text-jade'
          "
        >
          {{ item.label }}
        </RouterLink>
      </nav>

      <div class="hidden items-center gap-2 md:flex">
        <template v-if="auth.isLoggedIn">
          <div ref="userMenuRef" class="relative">
            <button
              type="button"
              class="flex items-center gap-2 rounded-full border border-ink/5 bg-white/70 py-1.5 pl-1.5 pr-3 text-sm font-semibold transition hover:border-jade/20"
              @click="userMenuOpen = !userMenuOpen"
            >
              <span
                class="grid h-8 w-8 place-items-center rounded-full text-xs font-bold text-white"
                :style="{ backgroundColor: auth.user.avatarColor }"
              >
                {{ auth.user.nickname.slice(0, 1) }}
              </span>
              <span class="max-w-20 truncate">{{ auth.user.nickname }}</span>
              <span class="text-[10px] text-ink/40">▾</span>
            </button>
            <Transition name="fade">
              <div
                v-if="userMenuOpen"
                class="card-base absolute right-0 top-12 z-50 w-52 overflow-hidden p-2 shadow-xl"
              >
                <div class="px-3 py-2">
                  <p class="text-sm font-semibold">{{ auth.user.nickname }}</p>
                  <p class="mt-0.5 text-xs text-ink/50">@{{ auth.user.username }}</p>
                </div>
                <div class="my-1 h-px bg-ink/5"></div>
                <RouterLink
                  :to="{ name: 'account', query: { tab: 'items' } }"
                  class="block rounded-xl px-3 py-2 text-sm text-ink-soft transition hover:bg-jade/10 hover:text-jade"
                >
                  我的闲置
                </RouterLink>
                <RouterLink
                  :to="{ name: 'account', query: { tab: 'favorites' } }"
                  class="block rounded-xl px-3 py-2 text-sm text-ink-soft transition hover:bg-jade/10 hover:text-jade"
                >
                  我的收藏
                </RouterLink>
                <RouterLink
                  :to="{ name: 'account', query: { tab: 'messages' } }"
                  class="block rounded-xl px-3 py-2 text-sm text-ink-soft transition hover:bg-jade/10 hover:text-jade"
                >
                  私信消息
                </RouterLink>
                <RouterLink
                  v-if="auth.isAdmin"
                  :to="{ name: 'admin' }"
                  class="block rounded-xl px-3 py-2 text-sm text-ink-soft transition hover:bg-jade/10 hover:text-jade"
                >
                  运营看板
                </RouterLink>
                <button
                  type="button"
                  class="mt-1 block w-full rounded-xl px-3 py-2 text-left text-sm text-coral transition hover:bg-coral/10"
                  @click="logout"
                >
                  退出登录
                </button>
              </div>
            </Transition>
          </div>
        </template>
        <template v-else>
          <RouterLink to="/login" class="btn-ghost">登录</RouterLink>
          <RouterLink to="/register" class="btn-primary !px-5 !py-2">加入青鲤集</RouterLink>
        </template>
      </div>

      <button
        type="button"
        class="grid h-10 w-10 place-items-center rounded-full border border-ink/10 bg-white/70 text-lg md:hidden"
        aria-label="打开菜单"
        @click="mobileOpen = !mobileOpen"
      >
        {{ mobileOpen ? '✕' : '☰' }}
      </button>
    </div>

    <Transition name="fade">
      <div v-if="mobileOpen" class="border-t border-ink/5 bg-cream/95 px-5 py-4 md:hidden">
        <nav class="flex flex-col gap-1">
          <RouterLink
            v-for="item in navItems"
            :key="item.name"
            :to="item.to"
            class="rounded-2xl px-4 py-3 text-sm font-semibold transition"
            :class="
              isActive(item.name)
                ? 'bg-jade/10 text-jade'
                : 'text-ink-soft hover:bg-jade/5'
            "
          >
            {{ item.label }}
          </RouterLink>
        </nav>
        <div class="mt-3 border-t border-ink/5 pt-3">
          <template v-if="auth.isLoggedIn">
            <div class="flex items-center gap-3 px-2 py-2">
              <span
                class="grid h-10 w-10 place-items-center rounded-full text-sm font-bold text-white"
                :style="{ backgroundColor: auth.user.avatarColor }"
              >
                {{ auth.user.nickname.slice(0, 1) }}
              </span>
              <div>
                <p class="text-sm font-semibold">{{ auth.user.nickname }}</p>
                <p class="text-xs text-ink/50">{{ auth.user.campus }}</p>
              </div>
            </div>
            <div class="mt-2 grid grid-cols-2 gap-2">
              <RouterLink
                :to="{ name: 'account', query: { tab: 'items' } }"
                class="btn-secondary !py-2 text-xs"
              >
                个人中心
              </RouterLink>
              <button type="button" class="btn-secondary !py-2 text-xs text-coral" @click="logout">
                退出登录
              </button>
            </div>
          </template>
          <template v-else>
            <div class="grid grid-cols-2 gap-2">
              <RouterLink to="/login" class="btn-secondary !py-2 text-xs">登录</RouterLink>
              <RouterLink to="/register" class="btn-primary !py-2 text-xs">加入青鲤集</RouterLink>
            </div>
          </template>
        </div>
      </div>
    </Transition>
  </header>
</template>
