<script setup>
import { computed, onMounted, ref } from 'vue';
import { api } from '../api/http.js';
import { CATEGORY_MAP, ITEM_STATUS, ORDER_STATUS } from '../constants.js';
import { useToast } from '../composables/toast.js';
import { formatDate, formatMoney } from '../utils/format.js';
import ItemCover from '../components/ItemCover.vue';
import EmptyState from '../components/EmptyState.vue';

const toast = useToast();
const overview = ref(null);
const loading = ref(true);
const errorText = ref('');
const actionId = ref(null);

const statCards = computed(() => {
  const counts = overview.value?.counts || {};
  return [
    { label: '在售闲置', value: counts.onSale ?? '—', icon: '📦', tone: 'bg-jade/10 text-jade' },
    { label: '已售出', value: counts.sold ?? '—', icon: '🌱', tone: 'bg-amber/15 text-amber' },
    { label: '注册用户', value: counts.users ?? '—', icon: '👥', tone: 'bg-sky-100 text-sky-700' },
    { label: '完成交易', value: counts.completedOrders ?? '—', icon: '🤝', tone: 'bg-emerald-100 text-emerald-700' },
  ];
});

const categories = computed(() => overview.value?.categories || []);
const maxCategory = computed(() => Math.max(1, ...categories.value.map((item) => item.count)));

const orderRows = computed(() => {
  const rows = overview.value?.orderStatus || [];
  const total = rows.reduce((sum, row) => sum + row.count, 0);
  return ['pending', 'accepted', 'completed', 'rejected', 'cancelled'].map((status) => {
    const count = rows.find((row) => row.status === status)?.count || 0;
    return {
      status,
      count,
      label: ORDER_STATUS[status]?.label || status,
      className: ORDER_STATUS[status]?.class || '',
      percent: total ? Math.round((count / total) * 100) : 0,
    };
  });
});

const totalOrders = computed(() =>
  (overview.value?.orderStatus || []).reduce((sum, row) => sum + row.count, 0),
);

async function load() {
  loading.value = true;
  errorText.value = '';
  try {
    overview.value = await api.get('/admin/overview');
  } catch (error) {
    errorText.value = error.message;
  } finally {
    loading.value = false;
  }
}

async function toggleStatus(item) {
  if (actionId.value) return;
  const nextStatus = item.status === 'on_sale' ? 'off_shelf' : 'on_sale';
  actionId.value = item.id;
  try {
    await api.patch(`/admin/items/${item.id}/status`, { status: nextStatus });
    toast.success(nextStatus === 'on_sale' ? '已恢复上架' : '已下架该闲置');
    await load();
  } catch (error) {
    toast.error(error.message);
  } finally {
    actionId.value = null;
  }
}

onMounted(load);
</script>

<template>
  <div class="container-page py-8 sm:py-10">
    <div class="flex flex-wrap items-end justify-between gap-3">
      <div>
        <p class="section-eyebrow">Admin Dashboard</p>
        <h1 class="mt-2 font-display text-3xl font-bold text-ink sm:text-4xl">运营看板</h1>
        <p class="mt-2 text-sm text-ink-soft">查看青鲤集的实时数据，管理在架商品与用户。</p>
      </div>
      <button type="button" class="btn-secondary" :disabled="loading" @click="load">
        {{ loading ? '刷新中…' : '刷新数据' }}
      </button>
    </div>

    <div v-if="loading && !overview" class="mt-7 space-y-5">
      <div class="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <div v-for="n in 4" :key="n" class="card-base h-28 animate-pulse bg-ink/5"></div>
      </div>
      <div class="grid gap-5 lg:grid-cols-2">
        <div class="card-base h-72 animate-pulse bg-ink/5"></div>
        <div class="card-base h-72 animate-pulse bg-ink/5"></div>
      </div>
    </div>

    <div v-else-if="errorText" class="mt-7">
      <EmptyState emoji="🐠" title="看板加载失败" :description="errorText">
        <button type="button" class="btn-primary" @click="load">重新加载</button>
      </EmptyState>
    </div>

    <template v-else-if="overview">
      <!-- Stats -->
      <div class="mt-7 grid grid-cols-2 gap-4 lg:grid-cols-4">
        <div v-for="card in statCards" :key="card.label" class="card-base flex items-center gap-4 p-5">
          <span class="grid h-12 w-12 shrink-0 place-items-center rounded-2xl text-xl" :class="card.tone">
            {{ card.icon }}
          </span>
          <div>
            <p class="text-xs text-ink/45">{{ card.label }}</p>
            <p class="mt-1 font-display text-3xl font-bold text-ink">{{ card.value }}</p>
          </div>
        </div>
      </div>

      <div class="mt-5 grid items-start gap-5 lg:grid-cols-[1.05fr_0.95fr]">
        <!-- Category distribution -->
        <section class="card-base p-5 sm:p-6">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="font-display text-xl font-bold text-ink">在售分类分布</h2>
              <p class="mt-1 text-xs text-ink/45">当前在架 {{ overview.counts.onSale }} 件闲置</p>
            </div>
            <span class="text-2xl">📊</span>
          </div>
          <div class="mt-5 space-y-3.5">
            <div v-for="category in categories" :key="category.key">
              <div class="flex items-center justify-between text-xs">
                <span class="flex items-center gap-1.5 font-medium text-ink-soft">
                  <span>{{ category.emoji }}</span>{{ category.name }}
                </span>
                <span class="font-semibold text-ink">{{ category.count }} 件</span>
              </div>
              <div class="mt-1.5 h-2 overflow-hidden rounded-full bg-ink/5">
                <div
                  class="h-full rounded-full bg-gradient-to-r from-jade to-emerald-400 transition-all duration-500"
                  :style="{ width: `${(category.count / maxCategory) * 100}%` }"
                ></div>
              </div>
            </div>
          </div>
        </section>

        <!-- Order status -->
        <section class="card-base p-5 sm:p-6">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="font-display text-xl font-bold text-ink">订单状态分布</h2>
              <p class="mt-1 text-xs text-ink/45">共 {{ totalOrders }} 笔订单</p>
            </div>
            <span class="text-2xl">🧾</span>
          </div>
          <div class="mt-5 space-y-3">
            <div
              v-for="row in orderRows"
              :key="row.status"
              class="rounded-2xl border border-ink/5 bg-white/50 px-4 py-3"
            >
              <div class="flex items-center justify-between gap-3">
                <span class="pill" :class="row.className">{{ row.label }}</span>
                <span class="text-sm font-bold text-ink">{{ row.count }} 笔 · {{ row.percent }}%</span>
              </div>
              <div class="mt-2 h-1.5 overflow-hidden rounded-full bg-ink/5">
                <div
                  class="h-full rounded-full bg-jade/70 transition-all duration-500"
                  :style="{ width: `${row.percent}%` }"
                ></div>
              </div>
            </div>
          </div>
          <div class="mt-5 grid grid-cols-2 gap-3">
            <div class="rounded-2xl bg-jade/5 px-4 py-3">
              <p class="text-xs text-ink/45">私信消息</p>
              <p class="mt-1 font-display text-2xl font-bold text-jade">{{ overview.counts.messages }}</p>
            </div>
            <div class="rounded-2xl bg-amber/10 px-4 py-3">
              <p class="text-xs text-ink/45">已预订</p>
              <p class="mt-1 font-display text-2xl font-bold text-amber">{{ overview.counts.reserved }}</p>
            </div>
          </div>
        </section>
      </div>

      <!-- Recent items -->
      <section class="card-base mt-5 overflow-hidden">
        <div class="flex flex-wrap items-center justify-between gap-2 p-5 sm:px-6">
          <div>
            <h2 class="font-display text-xl font-bold text-ink">最近发布的闲置</h2>
            <p class="mt-1 text-xs text-ink/45">管理员可将违规或异常闲置下架，也可恢复上架</p>
          </div>
          <span class="text-xs text-ink/40">共 {{ overview.recentItems.length }} 条展示</span>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full min-w-[720px] text-left text-sm">
            <thead class="bg-ink/[0.03] text-xs text-ink/45">
              <tr>
                <th class="px-6 py-3 font-semibold">物品</th>
                <th class="px-4 py-3 font-semibold">卖家</th>
                <th class="px-4 py-3 font-semibold">价格</th>
                <th class="px-4 py-3 font-semibold">状态</th>
                <th class="px-4 py-3 font-semibold">发布时间</th>
                <th class="px-6 py-3 text-right font-semibold">操作</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-ink/5">
              <tr v-for="item in overview.recentItems" :key="item.id" class="transition hover:bg-jade/[0.03]">
                <td class="px-6 py-3">
                  <div class="flex items-center gap-3">
                    <div class="h-11 w-14 shrink-0 overflow-hidden rounded-xl">
                      <ItemCover :item="item" />
                    </div>
                    <div class="min-w-0">
                      <RouterLink
                        :to="`/items/${item.id}`"
                        class="line-clamp-1 max-w-[240px] font-semibold text-ink transition hover:text-jade"
                      >
                        {{ item.title }}
                      </RouterLink>
                      <p class="mt-0.5 text-[11px] text-ink/40">
                        {{ CATEGORY_MAP[item.category]?.name || '其他闲置' }} · {{ item.campus }}
                      </p>
                    </div>
                  </div>
                </td>
                <td class="px-4 py-3 text-ink-soft">{{ item.sellerNickname }}</td>
                <td class="px-4 py-3 font-display font-bold text-jade">{{ formatMoney(item.price) }}</td>
                <td class="px-4 py-3">
                  <span class="pill" :class="ITEM_STATUS[item.status]?.class">
                    {{ ITEM_STATUS[item.status]?.label }}
                  </span>
                </td>
                <td class="px-4 py-3 text-xs text-ink/45">{{ formatDate(item.createdAt) }}</td>
                <td class="px-6 py-3 text-right">
                  <button
                    v-if="!['reserved', 'sold'].includes(item.status)"
                    type="button"
                    class="btn-secondary !px-3 !py-1.5 text-xs"
                    :disabled="actionId === item.id"
                    @click="toggleStatus(item)"
                  >
                    {{ actionId === item.id ? '处理中…' : item.status === 'on_sale' ? '下架' : '上架' }}
                  </button>
                  <span v-else class="text-xs text-ink/35">交易中/已成交</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- Recent users -->
      <section class="card-base mt-5 p-5 sm:p-6">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 class="font-display text-xl font-bold text-ink">最近加入的同学</h2>
            <p class="mt-1 text-xs text-ink/45">共 {{ overview.counts.users }} 位注册用户</p>
          </div>
          <span class="text-2xl">👋</span>
        </div>
        <div class="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <div
            v-for="user in overview.recentUsers"
            :key="user.id"
            class="flex items-center gap-3 rounded-2xl border border-ink/5 bg-white/50 p-3.5"
          >
            <span
              class="grid h-10 w-10 shrink-0 place-items-center rounded-full text-sm font-bold text-white"
              :style="{ backgroundColor: user.avatarColor || '#1f7a5c' }"
            >
              {{ user.nickname.slice(0, 1) }}
            </span>
            <div class="min-w-0">
              <p class="truncate text-sm font-semibold text-ink">
                {{ user.nickname }}
                <span v-if="user.role === 'admin'" class="pill ml-1 bg-amber/15 text-amber">管理员</span>
              </p>
              <p class="mt-0.5 truncate text-[11px] text-ink/40">
                @{{ user.username }} · {{ user.campus }} · {{ formatDate(user.createdAt) }}
              </p>
            </div>
          </div>
        </div>
      </section>
    </template>
  </div>
</template>
