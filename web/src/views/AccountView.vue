<script setup>
import { computed } from 'vue';
import { useRoute } from 'vue-router';
import { useAuthStore } from '../stores/auth.js';
import { formatDate } from '../utils/format.js';
import MyItemsPanel from '../components/account/MyItemsPanel.vue';
import OrdersPanel from '../components/account/OrdersPanel.vue';
import FavoritesPanel from '../components/account/FavoritesPanel.vue';
import MessagesPanel from '../components/account/MessagesPanel.vue';
import ProfilePanel from '../components/account/ProfilePanel.vue';

const route = useRoute();
const auth = useAuthStore();

const tabs = [
  { key: 'items', label: '我的发布', icon: '📦', component: MyItemsPanel },
  { key: 'bought', label: '我买到的', icon: '🛒', component: OrdersPanel, props: { role: 'buyer' } },
  { key: 'sold', label: '我卖出的', icon: '🌱', component: OrdersPanel, props: { role: 'seller' } },
  { key: 'favorites', label: '我的收藏', icon: '♡', component: FavoritesPanel },
  { key: 'messages', label: '私信消息', icon: '💬', component: MessagesPanel },
  { key: 'profile', label: '个人资料', icon: '👤', component: ProfilePanel },
];

const activeKey = computed(() => {
  const tab = String(route.query.tab || 'items');
  return tabs.some((item) => item.key === tab) ? tab : 'items';
});

const currentTab = computed(() => tabs.find((item) => item.key === activeKey.value) || tabs[0]);
</script>

<template>
  <div class="container-page py-8 sm:py-10">
    <!-- Profile hero -->
    <section class="relative overflow-hidden rounded-[2.5rem] bg-jade-dark px-6 py-8 text-cream sm:px-9">
      <div class="absolute -right-16 -top-20 h-64 w-64 rounded-full bg-jade/40"></div>
      <div class="absolute -bottom-24 left-1/3 h-56 w-56 rounded-full bg-amber/15"></div>
      <div class="relative flex flex-col gap-6 sm:flex-row sm:items-center sm:justify-between">
        <div class="flex items-center gap-4">
          <span
            class="grid h-16 w-16 shrink-0 place-items-center rounded-3xl text-2xl font-bold text-white shadow-lg"
            :style="{ backgroundColor: auth.user?.avatarColor || '#1f7a5c' }"
          >
            {{ (auth.user?.nickname || '我').slice(0, 1) }}
          </span>
          <div class="min-w-0">
            <p class="text-xs font-semibold uppercase tracking-[0.2em] text-amber">My Qingli</p>
            <h1 class="mt-1.5 font-display text-2xl font-bold sm:text-3xl">
              {{ auth.user?.nickname }} 的个人中心
            </h1>
            <p class="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-cream/55">
              <span>@{{ auth.user?.username }}</span>
              <span>{{ auth.user?.campus }}</span>
              <span>{{ formatDate(auth.user?.createdAt) }} 加入</span>
              <span class="rounded-full bg-cream/10 px-2 py-0.5 text-cream/80">
                {{ auth.isAdmin ? '管理员' : '校园同学' }}
              </span>
            </p>
          </div>
        </div>
        <div class="flex flex-wrap gap-2">
          <RouterLink
            to="/publish"
            class="inline-flex items-center gap-2 rounded-full bg-amber px-5 py-2.5 text-sm font-bold text-ink transition hover:-translate-y-0.5 hover:bg-amber/90"
          >
            + 发布闲置
          </RouterLink>
          <RouterLink
            to="/market"
            class="inline-flex items-center gap-2 rounded-full border border-cream/20 px-5 py-2.5 text-sm font-semibold text-cream transition hover:bg-cream/10"
          >
            去集市逛逛
          </RouterLink>
        </div>
      </div>
    </section>

    <!-- Tabs -->
    <nav class="mt-6 flex gap-1.5 overflow-x-auto pb-1">
      <RouterLink
        v-for="tab in tabs"
        :key="tab.key"
        :to="{ name: 'account', query: { tab: tab.key } }"
        class="flex shrink-0 items-center gap-1.5 rounded-full px-4 py-2.5 text-sm font-semibold transition"
        :class="
          activeKey === tab.key
            ? 'bg-ink text-cream shadow-md'
            : 'bg-white/60 text-ink-soft hover:bg-white hover:text-jade'
        "
      >
        <span>{{ tab.icon }}</span>{{ tab.label }}
      </RouterLink>
    </nav>

    <div class="mt-6">
      <component :is="currentTab.component" v-bind="currentTab.props || {}" :key="currentTab.key" />
    </div>
  </div>
</template>
