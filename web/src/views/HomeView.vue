<script setup>
import { computed, onMounted, ref } from 'vue';
import { useRouter } from 'vue-router';
import { api } from '../api/http.js';
import { CATEGORIES } from '../constants.js';
import { useToast } from '../composables/toast.js';
import ItemCard from '../components/ItemCard.vue';
import SkeletonCard from '../components/SkeletonCard.vue';
import EmptyState from '../components/EmptyState.vue';
import BrandMark from '../components/BrandMark.vue';

const router = useRouter();
const toast = useToast();

const stats = ref(null);
const items = ref([]);
const loading = ref(true);
const failed = ref(false);
const keyword = ref('');

const metrics = computed(() => {
  const counts = stats.value?.counts || {};
  return [
    { value: counts.onSale ?? '—', label: '件闲置在售' },
    { value: counts.sold ?? '—', label: '件已找到新主人' },
    { value: counts.users ?? '—', label: '位校园同学' },
    { value: counts.completedOrders ?? '—', label: '笔交易已完成' },
  ];
});

const categories = computed(() =>
  CATEGORIES.map((category) => ({
    ...category,
    count: stats.value?.categories?.find((item) => item.key === category.key)?.count ?? 0,
  })),
);

const floatingItems = [
  { emoji: '📚', name: '高数上下册', price: '¥28', position: 'left-0 top-10', tilt: '-6deg', delay: '0s' },
  { emoji: '🎧', name: '降噪耳机', price: '¥320', position: 'right-0 top-20', tilt: '5deg', delay: '0.9s' },
  { emoji: '🚲', name: '山地车', price: '¥680', position: 'bottom-16 left-3', tilt: '4deg', delay: '1.5s' },
  { emoji: '🎸', name: '民谣吉他', price: '¥199', position: 'bottom-6 right-2', tilt: '-4deg', delay: '0.5s' },
];

const popular = ['教材', '耳机', '山地车', '台灯', '吉他'];

async function load() {
  loading.value = true;
  failed.value = false;
  try {
    const [statsData, listData] = await Promise.all([
      api.get('/stats'),
      api.get('/items?sort=latest&pageSize=8'),
    ]);
    stats.value = statsData;
    items.value = listData.items;
  } catch (error) {
    failed.value = true;
    toast.error(error.message);
  } finally {
    loading.value = false;
  }
}

function goSearch() {
  const q = keyword.value.trim();
  router.push({ name: 'market', query: q ? { q } : {} });
}

function goKeyword(word) {
  router.push({ name: 'market', query: { q: word } });
}

onMounted(load);
</script>

<template>
  <div>
    <!-- Hero -->
    <section class="relative overflow-hidden">
      <div class="container-page grid items-center gap-10 pb-10 pt-8 lg:grid-cols-[1.08fr_0.92fr] lg:pb-16 lg:pt-14">
        <div class="relative z-10">
          <p class="inline-flex items-center gap-2 rounded-full border border-jade/15 bg-white/60 px-3.5 py-1.5 text-xs font-semibold text-jade">
            <span class="h-1.5 w-1.5 rounded-full bg-amber"></span>
            云南大学 · 校园闲置流转计划
          </p>
          <h1 class="mt-5 font-display text-4xl font-bold leading-[1.16] tracking-tight text-ink sm:text-5xl lg:text-[3.65rem]">
            让闲置，<br />
            游到下一位<span class="relative text-jade">主人<span class="absolute inset-x-0 bottom-1 -z-10 h-3 rounded-full bg-amber/35"></span></span>手里
          </h1>
          <p class="mt-5 max-w-xl text-sm leading-7 text-ink-soft sm:text-base">
            课本、耳机、单车、台灯……那些在宿舍角落落灰的好东西，在青鲤集遇见下一位需要它的同学。
            校内面交、私信沟通、零手续费，简单又安心。
          </p>

          <form class="mt-7 flex max-w-xl items-center gap-2 rounded-full border border-ink/5 bg-white/85 p-1.5 shadow-[0_18px_40px_-24px_rgba(20,60,50,0.5)] backdrop-blur" @submit.prevent="goSearch">
            <span class="pl-4 text-ink/35">⌕</span>
            <input
              v-model="keyword"
              type="search"
              class="min-w-0 flex-1 bg-transparent px-1 py-2.5 text-sm outline-none placeholder:text-ink/35"
              placeholder="搜一搜：考研书、耳机、单车…"
              aria-label="搜索闲置"
            />
            <button type="submit" class="btn-primary !px-6">开始淘</button>
          </form>

          <div class="mt-4 flex flex-wrap items-center gap-2 text-xs text-ink/45">
            <span>大家在搜：</span>
            <button
              v-for="word in popular"
              :key="word"
              type="button"
              class="rounded-full bg-white/70 px-2.5 py-1 transition hover:bg-jade/10 hover:text-jade"
              @click="goKeyword(word)"
            >
              {{ word }}
            </button>
          </div>

          <div class="mt-7 flex flex-wrap items-center gap-3">
            <RouterLink to="/publish" class="btn-primary !px-6 !py-3">
              发布我的闲置 <span aria-hidden="true">→</span>
            </RouterLink>
            <RouterLink to="/market" class="btn-secondary !px-6 !py-3">逛逛集市</RouterLink>
          </div>

          <div class="mt-6 flex items-center gap-3">
            <div class="flex -space-x-2">
              <span class="grid h-7 w-7 place-items-center rounded-full border-2 border-cream bg-jade text-[10px] font-bold text-white">王</span>
              <span class="grid h-7 w-7 place-items-center rounded-full border-2 border-cream bg-amber text-[10px] font-bold text-white">林</span>
              <span class="grid h-7 w-7 place-items-center rounded-full border-2 border-cream bg-[#4a6fa5] text-[10px] font-bold text-white">周</span>
              <span class="grid h-7 w-7 place-items-center rounded-full border-2 border-cream bg-[#8a5a9e] text-[10px] font-bold text-white">苏</span>
            </div>
            <p class="text-xs text-ink/50">已经有 {{ stats?.counts?.users ?? '—' }} 位同学，在校园里交换彼此的生活。</p>
          </div>
        </div>

        <div class="relative mx-auto h-[360px] w-full max-w-[500px] sm:h-[440px]">
          <div class="absolute inset-x-4 inset-y-3 rotate-2 rounded-[3rem] bg-jade/15 sm:inset-x-8"></div>
          <div class="absolute inset-x-2 inset-y-5 -rotate-2 rounded-[3rem] bg-jade-dark shadow-2xl shadow-jade/30 sm:inset-x-6">
            <div class="absolute -right-10 -top-10 h-44 w-44 rounded-full bg-jade/50"></div>
            <div class="absolute -bottom-12 -left-10 h-40 w-40 rounded-full bg-amber/25"></div>
            <div class="absolute left-8 top-8 h-16 w-16 rounded-full border border-cream/15"></div>
            <div class="absolute bottom-10 right-10 h-24 w-24 rounded-full border border-cream/10"></div>
          </div>

          <div class="absolute left-1/2 top-1/2 z-10 -translate-x-1/2 -translate-y-1/2">
            <div class="grid h-36 w-36 place-items-center rounded-full bg-cream shadow-2xl sm:h-44 sm:w-44">
              <BrandMark :size="120" />
            </div>
          </div>

          <div
            v-for="chip in floatingItems"
            :key="chip.name"
            class="animate-floaty absolute z-20 flex items-center gap-2 rounded-2xl border border-white/50 bg-white/90 px-3 py-2 shadow-xl shadow-ink/10 backdrop-blur sm:px-4 sm:py-2.5"
            :class="chip.position"
            :style="{ '--tilt': chip.tilt, animationDelay: chip.delay }"
          >
            <span class="text-xl sm:text-2xl">{{ chip.emoji }}</span>
            <span class="leading-tight">
              <span class="block text-[10px] font-medium text-ink/45 sm:text-[11px]">{{ chip.name }}</span>
              <span class="block font-display text-sm font-bold text-jade sm:text-base">{{ chip.price }}</span>
            </span>
          </div>

          <div class="absolute -bottom-4 left-1/2 z-20 -translate-x-1/2 whitespace-nowrap rounded-full bg-cream px-4 py-2 text-[11px] font-semibold text-ink-soft shadow-lg">
            校园面交 · 零手续费 · 同学之间
          </div>
        </div>
      </div>
    </section>

    <!-- Stats -->
    <section class="container-page">
      <div class="grid grid-cols-2 gap-3 sm:grid-cols-4 sm:gap-4">
        <div
          v-for="metric in metrics"
          :key="metric.label"
          class="card-base flex items-center gap-3 px-4 py-4 sm:px-5"
        >
          <span class="font-display text-2xl font-bold text-jade sm:text-3xl">{{ metric.value }}</span>
          <span class="text-xs leading-snug text-ink-soft">{{ metric.label }}</span>
        </div>
      </div>
    </section>

    <!-- Categories -->
    <section class="container-page mt-16">
      <div class="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p class="section-eyebrow">按分类逛逛</p>
          <h2 class="mt-2 font-display text-3xl font-bold text-ink">总有一件，正好需要</h2>
        </div>
        <RouterLink to="/market" class="btn-ghost">查看全部闲置 →</RouterLink>
      </div>

      <div class="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-7">
        <RouterLink
          v-for="category in categories"
          :key="category.key"
          :to="{ name: 'market', query: { category: category.key } }"
          class="group relative overflow-hidden rounded-3xl p-4 shadow-[0_10px_30px_-22px_rgba(20,60,50,0.5)] transition duration-300 hover:-translate-y-1.5 hover:shadow-[0_18px_36px_-22px_rgba(20,60,50,0.6)]"
          :style="{ background: category.bg }"
        >
          <div class="absolute -right-6 -top-6 h-20 w-20 rounded-full bg-white/35 transition group-hover:scale-110"></div>
          <span class="relative text-3xl">{{ category.emoji }}</span>
          <p class="relative mt-4 text-sm font-bold text-ink">{{ category.name }}</p>
          <p class="relative mt-0.5 text-[11px] text-ink/50">{{ category.count }} 件在售</p>
        </RouterLink>
      </div>
    </section>

    <!-- Latest items -->
    <section class="container-page mt-16">
      <div class="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p class="section-eyebrow">新鲜上架</p>
          <h2 class="mt-2 font-display text-3xl font-bold text-ink">刚游进集市的好东西</h2>
        </div>
        <RouterLink :to="{ name: 'market' }" class="btn-ghost">更多闲置 →</RouterLink>
      </div>

      <div v-if="loading" class="mt-7 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
        <SkeletonCard v-for="n in 8" :key="n" />
      </div>
      <EmptyState
        v-else-if="failed"
        class="mt-7"
        emoji="🐠"
        title="集市暂时没连上"
        description="后端服务可能还没启动，或者网络开了小差，稍后再试一次吧。"
      >
        <button type="button" class="btn-primary" @click="load">重新加载</button>
      </EmptyState>
      <EmptyState
        v-else-if="!items.length"
        class="mt-7"
        emoji="🪣"
        title="集市里还没有闲置"
        description="来做第一个发布闲置的同学吧。"
      >
        <RouterLink to="/publish" class="btn-primary">发布第一件</RouterLink>
      </EmptyState>
      <div v-else class="mt-7 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4 lg:gap-5">
        <ItemCard v-for="item in items" :key="item.id" :item="item" />
      </div>
    </section>

    <!-- Why -->
    <section class="container-page mt-16">
      <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div class="card-base p-5">
          <span class="grid h-10 w-10 place-items-center rounded-2xl bg-jade/10 text-lg">🏫</span>
          <h3 class="mt-4 font-semibold text-ink">校园面交</h3>
          <p class="mt-1.5 text-sm leading-relaxed text-ink-soft">约在图书馆、食堂或宿舍楼下，当面验货更踏实。</p>
        </div>
        <div class="card-base p-5">
          <span class="grid h-10 w-10 place-items-center rounded-2xl bg-amber/15 text-lg">💬</span>
          <h3 class="mt-4 font-semibold text-ink">私信沟通</h3>
          <p class="mt-1.5 text-sm leading-relaxed text-ink-soft">围绕每件闲置单独聊，价格、时间都能慢慢商量。</p>
        </div>
        <div class="card-base p-5">
          <span class="grid h-10 w-10 place-items-center rounded-2xl bg-jade/10 text-lg">🪙</span>
          <h3 class="mt-4 font-semibold text-ink">零手续费</h3>
          <p class="mt-1.5 text-sm leading-relaxed text-ink-soft">同学之间直接交易，平台不抽成、不加价。</p>
        </div>
        <div class="card-base p-5">
          <span class="grid h-10 w-10 place-items-center rounded-2xl bg-amber/15 text-lg">🌱</span>
          <h3 class="mt-4 font-semibold text-ink">循环利用</h3>
          <p class="mt-1.5 text-sm leading-relaxed text-ink-soft">少买一件新的，就让一件旧物多一段故事。</p>
        </div>
      </div>
    </section>

    <!-- How it works -->
    <section class="container-page mt-16">
      <div class="relative overflow-hidden rounded-[2.5rem] bg-jade-dark px-6 py-10 text-cream sm:px-10 lg:px-14 lg:py-14">
        <div class="absolute -right-20 -top-20 h-72 w-72 rounded-full bg-jade/40"></div>
        <div class="absolute -bottom-24 left-1/3 h-64 w-64 rounded-full bg-amber/15"></div>
        <div class="relative grid gap-8 lg:grid-cols-[0.85fr_1.15fr] lg:items-center">
          <div>
            <p class="text-xs font-semibold uppercase tracking-[0.22em] text-amber">Three Steps</p>
            <h2 class="mt-3 font-display text-3xl font-bold leading-snug sm:text-4xl">
              三步，把闲置<br />交给下一位同学
            </h2>
            <p class="mt-4 max-w-sm text-sm leading-7 text-cream/60">
              不需要复杂流程，也不用担心没人要。拍张照、写两句，剩下的交给青鲤集。
            </p>
            <RouterLink
              to="/publish"
              class="mt-6 inline-flex items-center gap-2 rounded-full bg-amber px-5 py-2.5 text-sm font-bold text-ink transition hover:-translate-y-0.5 hover:bg-amber/90"
            >
              现在就发布 <span aria-hidden="true">→</span>
            </RouterLink>
          </div>

          <div class="grid gap-3 sm:grid-cols-3">
            <div class="rounded-3xl border border-cream/10 bg-cream/5 p-5 backdrop-blur">
              <span class="font-display text-3xl font-bold text-amber">01</span>
              <h3 class="mt-3 font-semibold">拍照发布</h3>
              <p class="mt-1.5 text-sm leading-relaxed text-cream/60">选择分类，写清成色、价格和交易校区。</p>
            </div>
            <div class="rounded-3xl border border-cream/10 bg-cream/5 p-5 backdrop-blur">
              <span class="font-display text-3xl font-bold text-amber">02</span>
              <h3 class="mt-3 font-semibold">私信约看</h3>
              <p class="mt-1.5 text-sm leading-relaxed text-cream/60">买家发起预订或私信，双方约好面交时间。</p>
            </div>
            <div class="rounded-3xl border border-cream/10 bg-cream/5 p-5 backdrop-blur">
              <span class="font-display text-3xl font-bold text-amber">03</span>
              <h3 class="mt-3 font-semibold">当面成交</h3>
              <p class="mt-1.5 text-sm leading-relaxed text-cream/60">验货满意后确认完成，给闲置一个新家。</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>
