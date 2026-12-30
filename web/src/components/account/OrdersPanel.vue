<script setup>
import { computed, onMounted, ref } from 'vue';
import { api } from '../../api/http.js';
import { ORDER_STATUS } from '../../constants.js';
import { useToast } from '../../composables/toast.js';
import { formatDate, formatMoney } from '../../utils/format.js';
import ItemCover from '../ItemCover.vue';
import ConfirmDialog from '../ConfirmDialog.vue';
import EmptyState from '../EmptyState.vue';

const props = defineProps({
  role: { type: String, default: 'buyer' },
});

const toast = useToast();
const orders = ref([]);
const loading = ref(true);
const errorText = ref('');
const actionId = ref(null);
const confirmState = ref(null);
const confirming = ref(false);

const filtered = computed(() => orders.value.filter((order) => order.role === props.role));
const isBuyer = computed(() => props.role === 'buyer');

async function load() {
  loading.value = true;
  errorText.value = '';
  try {
    const data = await api.get('/orders');
    orders.value = data.orders;
  } catch (error) {
    errorText.value = error.message;
  } finally {
    loading.value = false;
  }
}

function actionsFor(order) {
  const list = [];
  if (order.role === 'seller' && order.status === 'pending') {
    list.push({ action: 'accept', label: '接受预订', kind: 'primary' });
    list.push({ action: 'reject', label: '拒绝', kind: 'ghost', confirm: true });
  }
  if (order.role === 'buyer' && order.status === 'pending') {
    list.push({ action: 'cancel', label: '取消预订', kind: 'ghost', confirm: true });
  }
  if (order.status === 'accepted') {
    list.push({ action: 'complete', label: '确认完成交易', kind: 'primary', confirm: true });
    list.push({ action: 'cancel', label: '取消交易', kind: 'ghost', confirm: true });
  }
  return list;
}

const confirmCopy = {
  complete: {
    title: '确认完成交易？',
    message: '确认后订单会被标记为已完成，物品将标记为已售出。请确保已经当面验货并完成交接。',
    confirmText: '确认完成',
    danger: false,
  },
  cancel: {
    title: '取消这笔预订？',
    message: '取消后物品会重新回到集市，其他同学可以继续预订。',
    confirmText: '确认取消',
    danger: true,
  },
  reject: {
    title: '拒绝这笔预订？',
    message: '拒绝后这位同学需要重新寻找其他闲置。',
    confirmText: '确认拒绝',
    danger: true,
  },
};

async function runAction(order, action) {
  if (actionId.value) return;
  actionId.value = order.id;
  try {
    await api.patch(`/orders/${order.id}`, { action });
    const messages = {
      accept: '已接受预订，物品会为你们保留',
      reject: '已拒绝这笔预订',
      complete: '交易已完成，恭喜这件闲置找到新主人',
      cancel: '订单已取消',
    };
    toast.success(messages[action] || '操作成功');
    confirmState.value = null;
    await load();
  } catch (error) {
    toast.error(error.message);
  } finally {
    actionId.value = null;
  }
}

function handleAction(order, actionDef) {
  if (actionDef.confirm) {
    confirmState.value = { order, action: actionDef.action };
    return;
  }
  runAction(order, actionDef.action);
}

async function confirmAction() {
  if (!confirmState.value || confirming.value) return;
  confirming.value = true;
  const { order, action } = confirmState.value;
  await runAction(order, action);
  confirming.value = false;
}

onMounted(load);
</script>

<template>
  <div>
    <div v-if="loading" class="space-y-4">
      <div v-for="n in 2" :key="n" class="card-base flex gap-4 p-4">
        <div class="h-20 w-24 shrink-0 animate-pulse rounded-2xl bg-ink/5"></div>
        <div class="flex-1 space-y-3 py-1">
          <div class="h-4 w-24 animate-pulse rounded-full bg-ink/5"></div>
          <div class="h-5 w-2/3 animate-pulse rounded-full bg-ink/5"></div>
          <div class="h-4 w-1/2 animate-pulse rounded-full bg-ink/5"></div>
        </div>
      </div>
    </div>

    <EmptyState
      v-else-if="errorText"
      emoji="🐠"
      title="订单加载失败"
      :description="errorText"
    >
      <button type="button" class="btn-primary" @click="load">重新加载</button>
    </EmptyState>

    <EmptyState
      v-else-if="!filtered.length"
      :emoji="isBuyer ? '🛒' : '🌱'"
      :title="isBuyer ? '还没有预订记录' : '还没有卖出记录'"
      :description="
        isBuyer
          ? '去集市逛逛，遇到心动的闲置就点一下「预订」。'
          : '发布一件闲置，等有缘的同学来把它带走吧。'
      "
    >
      <RouterLink v-if="isBuyer" to="/market" class="btn-primary">逛逛闲置集市</RouterLink>
      <RouterLink v-else to="/publish" class="btn-primary">发布一件闲置</RouterLink>
    </EmptyState>

    <div v-else class="space-y-4">
      <div class="flex items-center justify-between px-1">
        <p class="text-xs text-ink/45">共 {{ filtered.length }} 笔记录</p>
        <RouterLink
          v-if="!isBuyer"
          to="/publish"
          class="text-xs font-semibold text-jade hover:underline"
        >
          + 继续发布
        </RouterLink>
      </div>

      <div v-for="order in filtered" :key="order.id" class="card-base p-4 sm:p-5">
        <div class="flex flex-col gap-4 sm:flex-row">
          <RouterLink
            :to="`/items/${order.itemId}`"
            class="aspect-[4/3] w-full shrink-0 overflow-hidden rounded-2xl sm:w-28"
          >
            <ItemCover :item="order.item" />
          </RouterLink>

          <div class="min-w-0 flex-1">
            <div class="flex flex-wrap items-center gap-2">
              <span class="pill" :class="ORDER_STATUS[order.status]?.class">
                {{ ORDER_STATUS[order.status]?.label }}
              </span>
              <span class="text-[11px] text-ink/35">订单号 #{{ order.id }}</span>
            </div>
            <RouterLink
              :to="`/items/${order.itemId}`"
              class="mt-2 line-clamp-1 block font-semibold text-ink transition hover:text-jade"
            >
              {{ order.item.title }}
            </RouterLink>
            <div class="mt-2 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-ink/45">
              <span class="font-display text-lg font-bold text-jade">{{ formatMoney(order.item.price) }}</span>
              <span>
                {{ isBuyer ? '卖家' : '买家' }}：
                <span class="font-medium text-ink-soft">
                  {{ isBuyer ? order.sellerNickname : order.buyerNickname }}
                </span>
              </span>
              <span>{{ formatDate(order.createdAt, true) }}</span>
            </div>
            <p
              v-if="order.message"
              class="mt-2 rounded-2xl bg-ink/[0.03] px-3 py-2 text-xs leading-relaxed text-ink-soft"
            >
              留言：{{ order.message }}
            </p>
            <p v-if="order.status === 'accepted'" class="mt-2 text-xs text-sky-700">
              订单已确认，请通过私信约好面交时间，验货后再点「确认完成交易」。
            </p>
            <p v-else-if="order.status === 'pending' && isBuyer" class="mt-2 text-xs text-amber">
              已发送预订请求，等待卖家确认中。
            </p>
            <p v-else-if="order.status === 'pending' && !isBuyer" class="mt-2 text-xs text-amber">
              有同学想预订这件闲置，尽快回复 TA 吧。
            </p>
            <p v-else-if="order.status === 'completed'" class="mt-2 text-xs text-emerald-700">
              交易已完成，感谢让闲置继续流转。
            </p>
          </div>
        </div>

        <div class="mt-4 flex flex-wrap items-center justify-end gap-2 border-t border-ink/5 pt-3">
          <RouterLink :to="`/items/${order.itemId}`" class="btn-ghost !py-2 text-xs">
            查看物品
          </RouterLink>
          <button
            v-for="actionDef in actionsFor(order)"
            :key="actionDef.action"
            type="button"
            class="!px-4 !py-2 text-xs"
            :class="actionDef.kind === 'primary' ? 'btn-primary' : 'btn-ghost text-coral'"
            :disabled="actionId === order.id"
            @click="handleAction(order, actionDef)"
          >
            {{ actionId === order.id ? '处理中…' : actionDef.label }}
          </button>
        </div>
      </div>
    </div>

    <ConfirmDialog
      :open="Boolean(confirmState)"
      :title="confirmCopy[confirmState?.action]?.title || '确认操作'"
      :message="confirmCopy[confirmState?.action]?.message || ''"
      :confirm-text="confirmCopy[confirmState?.action]?.confirmText || '确认'"
      :danger="confirmCopy[confirmState?.action]?.danger || false"
      :loading="confirming || actionId === confirmState?.order?.id"
      @cancel="confirmState = null"
      @confirm="confirmAction"
    />
  </div>
</template>
