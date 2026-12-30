<script setup>
import { computed, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { api } from '../api/http.js';
import {
  CATEGORY_MAP,
  CONDITION_MAP,
  ITEM_STATUS,
} from '../constants.js';
import { useAuthStore } from '../stores/auth.js';
import { useToast } from '../composables/toast.js';
import { formatDate, formatMoney, formatPrice } from '../utils/format.js';
import ItemCover from '../components/ItemCover.vue';
import ItemCard from '../components/ItemCard.vue';
import UiModal from '../components/UiModal.vue';
import ChatPanel from '../components/ChatPanel.vue';
import EmptyState from '../components/EmptyState.vue';

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();
const toast = useToast();

const data = ref(null);
const loading = ref(true);
const errorText = ref('');
const favoriteBusy = ref(false);
const orderModalOpen = ref(false);
const chatModalOpen = ref(false);
const orderMessage = ref('');
const ordering = ref(false);

const item = computed(() => data.value?.item || null);
const seller = computed(() => data.value?.seller || null);
const related = computed(() => data.value?.related || []);
const category = computed(() => CATEGORY_MAP[item.value?.category] || null);
const condition = computed(() => CONDITION_MAP[item.value?.condition] || null);
const statusMeta = computed(() => ITEM_STATUS[item.value?.status] || ITEM_STATUS.on_sale);
const isOwner = computed(() => Boolean(auth.isLoggedIn && item.value && auth.user.id === item.value.sellerId));
const hasActiveOrder = computed(() => Number(item.value?.activeOrderCount || 0) > 0);

const orderButtonLabel = computed(() => {
  if (!item.value) return '预订';
  if (isOwner.value) return '编辑这件闲置';
  if (item.value.status === 'on_sale') {
    return hasActiveOrder.value ? '已有同学正在沟通' : '预订这件闲置';
  }
  if (item.value.status === 'reserved') return '这件闲置已预订';
  if (item.value.status === 'sold') return '这件闲置已售出';
  return '这件闲置暂时下架';
});

async function load(id) {
  loading.value = true;
  errorText.value = '';
  try {
    data.value = await api.get(`/items/${id}`);
  } catch (error) {
    errorText.value = error.message;
    data.value = null;
  } finally {
    loading.value = false;
  }
}

function requireLogin() {
  if (auth.isLoggedIn) return true;
  router.push({ name: 'login', query: { redirect: route.fullPath } });
  return false;
}

async function toggleFavorite() {
  if (!requireLogin() || !item.value || favoriteBusy.value) return;
  favoriteBusy.value = true;
  try {
    const result = await api.post(`/items/${item.value.id}/favorite`);
    item.value.isFavorite = result.favorited;
    item.value.favCount = result.count;
    toast.success(result.favorited ? '已加入收藏，随时回来看看' : '已取消收藏');
  } catch (error) {
    toast.error(error.message);
  } finally {
    favoriteBusy.value = false;
  }
}

function handleOrderClick() {
  if (!item.value) return;
  if (isOwner.value) {
    router.push({ name: 'publish', query: { id: item.value.id } });
    return;
  }
  if (!requireLogin()) return;
  if (item.value.status !== 'on_sale') {
    toast.info(`这件闲置${statusMeta.value.label}，暂时不能预订`);
    return;
  }
  if (hasActiveOrder.value) {
    toast.info('已有同学正在和卖家沟通，换一件看看吧');
    return;
  }
  orderMessage.value = '';
  orderModalOpen.value = true;
}

async function submitOrder() {
  if (!item.value || ordering.value) return;
  ordering.value = true;
  try {
    await api.post('/orders', {
      itemId: item.value.id,
      message: orderMessage.value.trim(),
    });
    orderModalOpen.value = false;
    toast.success('预订请求已发送，等待卖家确认');
    await load(item.value.id);
  } catch (error) {
    toast.error(error.message);
  } finally {
    ordering.value = false;
  }
}

function openChat() {
  if (!item.value) return;
  if (isOwner.value) {
    toast.info('这是你发布的闲置，不需要和自己聊天哦');
    return;
  }
  if (!requireLogin()) return;
  chatModalOpen.value = true;
}

function formatOriginalPrice(value) {
  if (!value) return '';
  return formatPrice(value);
}

watch(
  () => route.params.id,
  (id) => {
    if (id) load(id);
  },
  { immediate: true },
);
</script>

<template>
  <div class="container-page py-7 sm:py-10">
    <!-- Loading -->
    <div v-if="loading" class="grid gap-8 lg:grid-cols-[1.05fr_0.95fr]">
      <div class="card-base aspect-[4/3] animate-pulse bg-ink/5"></div>
      <div class="space-y-4">
        <div class="h-4 w-32 animate-pulse rounded-full bg-ink/5"></div>
        <div class="h-9 w-4/5 animate-pulse rounded-2xl bg-ink/5"></div>
        <div class="h-12 w-1/2 animate-pulse rounded-2xl bg-ink/5"></div>
        <div class="h-28 w-full animate-pulse rounded-2xl bg-ink/5"></div>
        <div class="h-24 w-full animate-pulse rounded-2xl bg-ink/5"></div>
      </div>
    </div>

    <EmptyState
      v-else-if="errorText"
      emoji="🐟"
      title="没找到这件闲置"
      description="它可能已经被主人下架或删除了，去集市里看看别的吧。"
    >
      <div class="flex flex-wrap justify-center gap-2">
        <RouterLink to="/market" class="btn-primary">回到闲置集市</RouterLink>
        <button type="button" class="btn-secondary" @click="load(route.params.id)">再试一次</button>
      </div>
    </EmptyState>

    <template v-else-if="item">
      <nav class="flex flex-wrap items-center gap-1.5 text-xs text-ink/45">
        <RouterLink to="/" class="transition hover:text-jade">首页</RouterLink>
        <span>/</span>
        <RouterLink to="/market" class="transition hover:text-jade">闲置集市</RouterLink>
        <span>/</span>
        <RouterLink
          :to="{ name: 'market', query: { category: item.category } }"
          class="transition hover:text-jade"
        >
          {{ category?.name || '其他闲置' }}
        </RouterLink>
        <span>/</span>
        <span class="truncate text-ink/60">{{ item.title }}</span>
      </nav>

      <div class="mt-5 grid gap-8 lg:grid-cols-[1.05fr_0.95fr]">
        <!-- Left: cover -->
        <div>
          <div class="card-base relative aspect-[4/3] overflow-hidden !rounded-[2rem]">
            <ItemCover :item="item" />
            <div class="absolute left-4 top-4 flex flex-wrap gap-2">
              <span class="pill shadow-sm" :class="statusMeta.class">
                <span class="h-1.5 w-1.5 rounded-full" :class="statusMeta.dot"></span>
                {{ statusMeta.label }}
              </span>
              <span class="pill bg-white/80 text-ink-soft shadow-sm">{{ category?.name }}</span>
              <span class="pill bg-white/80 text-ink-soft shadow-sm">{{ condition?.name }}</span>
            </div>
            <div class="absolute bottom-4 right-4 rounded-full bg-ink/55 px-3 py-1.5 text-[11px] font-medium text-white backdrop-blur">
              已有 {{ item.views }} 次浏览
            </div>
          </div>

          <div class="mt-4 grid gap-3 sm:grid-cols-2">
            <div class="card-base p-4">
              <div class="flex items-center gap-2 text-sm font-semibold">
                <span class="grid h-8 w-8 place-items-center rounded-full bg-jade/10 text-base">🛡️</span>
                交易安全提示
              </div>
              <ul class="mt-3 space-y-1.5 text-xs leading-relaxed text-ink-soft">
                <li>· 约在校内公共区域当面验货</li>
                <li>· 不点击陌生链接、不提前转账</li>
                <li>· 确认物品无误再点「完成交易」</li>
              </ul>
            </div>
            <div class="card-base p-4">
              <div class="flex items-center gap-2 text-sm font-semibold">
                <span class="grid h-8 w-8 place-items-center rounded-full bg-amber/15 text-base">📍</span>
                交易信息
              </div>
              <div class="mt-3 space-y-1.5 text-xs text-ink-soft">
                <p>交易校区：<span class="font-semibold text-ink">{{ item.campus }}</span></p>
                <p>发布时间：<span class="font-semibold text-ink">{{ formatDate(item.createdAt) }}</span></p>
                <p>收藏人数：<span class="font-semibold text-ink">{{ item.favCount }} 人</span></p>
              </div>
            </div>
          </div>
        </div>

        <!-- Right: info -->
        <div>
          <h1 class="font-display text-3xl font-bold leading-snug text-ink sm:text-4xl">{{ item.title }}</h1>

          <div class="mt-4 flex flex-wrap items-end gap-x-3 gap-y-1">
            <span class="font-display text-4xl font-bold text-jade">{{ formatMoney(item.price) }}</span>
            <span v-if="item.originalPrice" class="pb-1 text-sm text-ink/40">
              原价 <span class="line-through">¥{{ formatOriginalPrice(item.originalPrice) }}</span>
            </span>
            <span v-if="item.originalPrice && item.originalPrice > item.price" class="pill mb-1 bg-amber/15 text-amber">
              省 ¥{{ formatPrice(item.originalPrice - item.price) }}
            </span>
          </div>

          <div class="mt-6 rounded-3xl bg-white/60 p-5">
            <p class="text-xs font-bold uppercase tracking-[0.16em] text-ink/40">物品描述</p>
            <p class="mt-3 whitespace-pre-wrap text-sm leading-7 text-ink-soft">{{ item.description }}</p>
          </div>

          <div class="card-base mt-4 flex items-center gap-3 p-4">
            <span
              class="grid h-12 w-12 shrink-0 place-items-center rounded-2xl text-base font-bold text-white"
              :style="{ backgroundColor: seller?.avatarColor || item.sellerColor || '#1f7a5c' }"
            >
              {{ (seller?.nickname || '同').slice(0, 1) }}
            </span>
            <div class="min-w-0 flex-1">
              <p class="flex items-center gap-2 text-sm font-semibold text-ink">
                {{ seller?.nickname || item.sellerNickname }}
                <span class="pill bg-jade/10 text-jade">卖家</span>
              </p>
              <p class="mt-1 truncate text-xs text-ink/45">
                {{ seller?.campus || item.campus }}
                <template v-if="seller?.contact"> · {{ seller.contact }}</template>
                <template v-else-if="!auth.isLoggedIn"> · 登录后可见联系方式</template>
              </p>
            </div>
            <span class="hidden text-2xl sm:block">🐟</span>
          </div>

          <div v-if="isOwner" class="mt-5 rounded-2xl border border-jade/15 bg-jade/5 px-4 py-3 text-xs leading-relaxed text-ink-soft">
            这是你发布的闲置。可以编辑标题、价格和描述，或前往个人中心管理上下架。
          </div>

          <div class="mt-6 flex flex-col gap-3 sm:flex-row">
            <button
              type="button"
              class="btn-primary flex-1 !py-3.5"
              :disabled="!isOwner && (item.status !== 'on_sale' || hasActiveOrder)"
              @click="handleOrderClick"
            >
              {{ orderButtonLabel }}
            </button>
            <button
              type="button"
              class="btn-secondary flex-1 !py-3.5"
              :disabled="favoriteBusy"
              @click="toggleFavorite"
            >
              <span :class="item.isFavorite ? 'text-coral' : ''">{{ item.isFavorite ? '♥' : '♡' }}</span>
              {{ item.isFavorite ? '已收藏' : '收藏' }}
              <span class="text-xs font-normal text-ink/40">{{ item.favCount }}</span>
            </button>
          </div>

          <div class="mt-3 flex flex-wrap gap-3">
            <button type="button" class="btn-ghost" @click="openChat">
              <span>💬</span> 私信卖家
            </button>
            <RouterLink
              v-if="isOwner"
              :to="{ name: 'publish', query: { id: item.id } }"
              class="btn-ghost"
            >
              ✎ 编辑这件闲置
            </RouterLink>
          </div>

          <p class="mt-5 text-xs leading-relaxed text-ink/40">
            小提示：下单不代表付款。卖家接受预订后，请在站内私信约好面交时间与地点，验货满意后再确认完成。
          </p>
        </div>
      </div>

      <!-- Related -->
      <section v-if="related.length" class="mt-16">
        <div class="flex items-end justify-between gap-3">
          <div>
            <p class="section-eyebrow">You may also like</p>
            <h2 class="mt-2 font-display text-2xl font-bold text-ink">同类闲置，也许也适合你</h2>
          </div>
          <RouterLink
            :to="{ name: 'market', query: { category: item.category } }"
            class="btn-ghost"
          >
            更多{{ category?.name }} →
          </RouterLink>
        </div>
        <div class="mt-5 grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
          <ItemCard v-for="relatedItem in related" :key="relatedItem.id" :item="relatedItem" />
        </div>
      </section>

      <!-- Order modal -->
      <UiModal
        :open="orderModalOpen"
        title="预订这件闲置"
        subtitle="先给卖家留个言，等 TA 接受后会为你们保留。"
        @close="orderModalOpen = false"
      >
        <div class="flex items-center gap-3 rounded-2xl bg-jade/5 p-3">
          <div class="h-16 w-20 shrink-0 overflow-hidden rounded-xl">
            <ItemCover :item="item" />
          </div>
          <div class="min-w-0">
            <p class="truncate text-sm font-semibold text-ink">{{ item.title }}</p>
            <p class="mt-1 font-display text-lg font-bold text-jade">{{ formatMoney(item.price) }}</p>
            <p class="text-[11px] text-ink/45">卖家：{{ seller?.nickname }}</p>
          </div>
        </div>
        <label class="label-base mt-4" for="order-message">给卖家留言（选填）</label>
        <textarea
          id="order-message"
          v-model="orderMessage"
          rows="4"
          maxlength="300"
          class="input-base resize-none"
          placeholder="例如：今晚八点在呈贡校区图书馆门口方便吗？想当面看看成色。"
        ></textarea>
        <p class="mt-2 text-right text-[11px] text-ink/35">{{ orderMessage.length }} / 300</p>
        <p class="mt-2 text-xs leading-relaxed text-ink/45">
          提交后可在「个人中心 → 我买到的」查看进度；卖家接受前，物品仍可被别人预订。
        </p>
        <template #footer>
          <button type="button" class="btn-secondary" :disabled="ordering" @click="orderModalOpen = false">
            再想想
          </button>
          <button type="button" class="btn-primary" :disabled="ordering" @click="submitOrder">
            {{ ordering ? '发送中…' : '发送预订请求' }}
          </button>
        </template>
      </UiModal>

      <!-- Chat modal -->
      <UiModal
        :open="chatModalOpen"
        title="和卖家聊聊"
        :subtitle="item.title"
        max-width="max-w-xl"
        @close="chatModalOpen = false"
      >
        <div class="h-[30rem]">
          <ChatPanel v-if="seller" :item-id="item.id" :peer="seller" />
        </div>
      </UiModal>
    </template>
  </div>
</template>
