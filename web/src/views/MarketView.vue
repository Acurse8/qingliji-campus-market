<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { api } from '../api/http.js';
import { CONDITION_MAP, SORT_OPTIONS, CATEGORIES } from '../constants.js';
import { useToast } from '../composables/toast.js';
import { toQueryString } from '../utils/format.js';
import ItemCard from '../components/ItemCard.vue';
import SkeletonCard from '../components/SkeletonCard.vue';
import EmptyState from '../components/EmptyState.vue';
import MarketFilters from '../components/MarketFilters.vue';

const route = useRoute();
const router = useRouter();
const toast = useToast();

const filters = reactive({
  q: '',
  category: '',
  condition: '',
  campus: '',
  sort: 'latest',
  page: 1,
});

const searchInput = ref('');
const showMobileFilters = ref(false);
const loading = ref(true);
const failed = ref(false);
const result = ref({ items: [], total: 0, page: 1, pageSize: 12, totalPages: 1 });
const statsCategories = ref([]);

const activeChips = computed(() => {
  const chips = [];
  if (filters.q) chips.push({ key: 'q', label: `搜索：${filters.q}` });
  if (filters.category) {
    chips.push({ key: 'category', label: CATEGORIES.find((c) => c.key === filters.category)?.name || '分类' });
  }
  if (filters.condition) {
    chips.push({ key: 'condition', label: CONDITION_MAP[filters.condition]?.name || '成色' });
  }
  if (filters.campus) chips.push({ key: 'campus', label: filters.campus });
  return chips;
});

const pageTokens = computed(() => {
  const total = result.value.totalPages;
  const current = filters.page;
  if (total <= 7) return Array.from({ length: total }, (_, index) => index + 1);
  const pages = Array.from(new Set([1, total, current - 1, current, current + 1]))
    .filter((page) => page >= 1 && page <= total)
    .sort((a, b) => a - b);
  const tokens = [];
  let previous = 0;
  for (const page of pages) {
    if (page - previous > 1) tokens.push('…');
    tokens.push(page);
    previous = page;
  }
  return tokens;
});

const sortLabel = computed(
  () => SORT_OPTIONS.find((option) => option.key === filters.sort)?.name || '最新发布',
);

function readFilters() {
  const query = route.query;
  filters.q = String(query.q || '');
  filters.category = String(query.category || '');
  filters.condition = String(query.condition || '');
  filters.campus = String(query.campus || '');
  filters.sort = String(query.sort || 'latest');
  filters.page = Math.max(1, Number.parseInt(query.page, 10) || 1);
  searchInput.value = filters.q;
}

function buildQuery(patch = {}) {
  const next = { ...filters, ...patch };
  const query = {};
  if (next.q) query.q = next.q;
  if (next.category) query.category = next.category;
  if (next.condition) query.condition = next.condition;
  if (next.campus) query.campus = next.campus;
  if (next.sort && next.sort !== 'latest') query.sort = next.sort;
  if (next.page > 1) query.page = String(next.page);
  return query;
}

function changeFilters(patch = {}) {
  const next = { ...filters, ...patch };
  if (!('page' in patch)) next.page = 1;
  router.replace({ name: 'market', query: buildQuery(next) });
  showMobileFilters.value = false;
}

function resetFilters() {
  router.replace({ name: 'market', query: {} });
  showMobileFilters.value = false;
}

function submitSearch() {
  changeFilters({ q: searchInput.value.trim() });
}

function removeChip(key) {
  changeFilters({ [key]: '' });
}

async function load() {
  loading.value = true;
  failed.value = false;
  try {
    const query = toQueryString({
      q: filters.q,
      category: filters.category,
      condition: filters.condition,
      campus: filters.campus,
      sort: filters.sort,
      page: filters.page,
      pageSize: 12,
    });
    result.value = await api.get(`/items${query}`);
  } catch (error) {
    failed.value = true;
    toast.error(error.message);
  } finally {
    loading.value = false;
  }
}

async function loadCategories() {
  try {
    const stats = await api.get('/stats');
    statsCategories.value = stats.categories;
  } catch {
    statsCategories.value = [];
  }
}

watch(
  () => route.query,
  () => {
    readFilters();
    load();
  },
  { immediate: true },
);

onMounted(loadCategories);
</script>

<template>
  <div class="container-page py-8 sm:py-10">
    <div class="flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <p class="section-eyebrow">Market</p>
        <h1 class="mt-2 font-display text-3xl font-bold text-ink sm:text-4xl">闲置集市</h1>
        <p class="mt-2 text-sm text-ink-soft">
          共 <span class="font-bold text-jade">{{ loading ? '…' : result.total }}</span> 件好物正在等待下一位主人
        </p>
      </div>
      <div class="flex items-center gap-2">
        <div class="relative">
          <select
            :value="filters.sort"
            class="appearance-none rounded-full border border-ink/10 bg-white/80 py-2.5 pl-4 pr-9 text-sm font-medium text-ink outline-none transition focus:border-jade/40"
            aria-label="排序方式"
            @change="changeFilters({ sort: $event.target.value })"
          >
            <option v-for="option in SORT_OPTIONS" :key="option.key" :value="option.key">
              {{ option.name }}
            </option>
          </select>
          <span class="pointer-events-none absolute right-3.5 top-1/2 -translate-y-1/2 text-xs text-ink/40">▾</span>
        </div>
        <button type="button" class="btn-secondary lg:hidden" @click="showMobileFilters = !showMobileFilters">
          筛选
        </button>
      </div>
    </div>

    <form class="mt-6 flex items-center gap-2 rounded-full border border-ink/5 bg-white/85 p-1.5 shadow-[0_14px_36px_-26px_rgba(20,60,50,0.6)]" @submit.prevent="submitSearch">
      <span class="pl-4 text-ink/35">⌕</span>
      <input
        v-model="searchInput"
        type="search"
        class="min-w-0 flex-1 bg-transparent px-1 py-2 text-sm outline-none placeholder:text-ink/35"
        placeholder="搜索标题或描述，例如：考研、耳机、台灯"
        aria-label="搜索闲置"
      />
      <button type="submit" class="btn-primary !px-5 !py-2">搜索</button>
    </form>

    <div class="mt-4 flex flex-wrap items-center gap-2">
      <button
        v-for="chip in activeChips"
        :key="chip.key"
        type="button"
        class="inline-flex items-center gap-1.5 rounded-full bg-jade/10 px-3 py-1.5 text-xs font-semibold text-jade transition hover:bg-jade/15"
        @click="removeChip(chip.key)"
      >
        {{ chip.label }} <span class="text-sm leading-none">×</span>
      </button>
      <span v-if="activeChips.length" class="text-xs text-ink/40">点击标签可移除</span>
    </div>

    <div v-if="showMobileFilters" class="mt-4 card-base p-5 lg:hidden">
      <MarketFilters
        :filters="filters"
        :categories="statsCategories"
        @change="changeFilters"
        @reset="resetFilters"
      />
    </div>

    <div class="mt-7 grid gap-7 lg:grid-cols-[248px_1fr]">
      <aside class="hidden lg:block">
        <div class="card-base sticky top-24 p-5">
          <MarketFilters
            :filters="filters"
            :categories="statsCategories"
            @change="changeFilters"
            @reset="resetFilters"
          />
        </div>
      </aside>

      <div class="min-w-0">
        <div class="mb-4 flex items-center justify-between">
          <p class="text-xs text-ink/45">按「{{ sortLabel }}」排列</p>
          <button
            v-if="result.totalPages > 1"
            type="button"
            class="text-xs text-ink/45"
          >
            第 {{ filters.page }} / {{ result.totalPages }} 页
          </button>
        </div>

        <div v-if="loading" class="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:gap-5">
          <SkeletonCard v-for="n in 9" :key="n" />
        </div>
        <EmptyState
          v-else-if="failed"
          emoji="🐠"
          title="集市暂时没连上"
          description="请确认后端服务已启动，或者稍后再试。"
        >
          <button type="button" class="btn-primary" @click="load">重新加载</button>
        </EmptyState>
        <EmptyState
          v-else-if="!result.items.length"
          emoji="🔍"
          title="没有找到匹配的闲置"
          description="换一个关键词，或者放宽成色、校区筛选再试试。"
        >
          <button type="button" class="btn-secondary" @click="resetFilters">清空全部条件</button>
        </EmptyState>
        <div v-else class="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:gap-5">
          <ItemCard v-for="item in result.items" :key="item.id" :item="item" />
        </div>

        <div v-if="!loading && !failed && result.totalPages > 1" class="mt-8 flex items-center justify-center gap-2">
          <button
            type="button"
            class="grid h-9 w-9 place-items-center rounded-full border border-ink/10 bg-white/60 text-sm text-ink-soft transition hover:border-jade/30 hover:text-jade disabled:opacity-30"
            :disabled="filters.page <= 1"
            aria-label="上一页"
            @click="changeFilters({ page: filters.page - 1 })"
          >
            ‹
          </button>
          <template v-for="(token, index) in pageTokens" :key="`${token}-${index}`">
            <span v-if="token === '…'" class="px-1 text-sm text-ink/35">…</span>
            <button
              v-else
              type="button"
              class="grid h-9 w-9 place-items-center rounded-full text-sm font-semibold transition"
              :class="
                token === filters.page
                  ? 'bg-jade text-white shadow-md shadow-jade/20'
                  : 'border border-ink/10 bg-white/60 text-ink-soft hover:border-jade/30 hover:text-jade'
              "
              @click="changeFilters({ page: token })"
            >
              {{ token }}
            </button>
          </template>
          <button
            type="button"
            class="grid h-9 w-9 place-items-center rounded-full border border-ink/10 bg-white/60 text-sm text-ink-soft transition hover:border-jade/30 hover:text-jade disabled:opacity-30"
            :disabled="filters.page >= result.totalPages"
            aria-label="下一页"
            @click="changeFilters({ page: filters.page + 1 })"
          >
            ›
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
