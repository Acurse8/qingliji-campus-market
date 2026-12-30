<script setup>
import { onMounted, ref } from 'vue';
import { api } from '../../api/http.js';
import { ITEM_STATUS } from '../../constants.js';
import { useToast } from '../../composables/toast.js';
import { formatMoney, timeAgo } from '../../utils/format.js';
import ItemCover from '../ItemCover.vue';
import ConfirmDialog from '../ConfirmDialog.vue';
import EmptyState from '../EmptyState.vue';

const toast = useToast();
const items = ref([]);
const loading = ref(true);
const errorText = ref('');
const actionId = ref(null);
const deleteTarget = ref(null);
const deleting = ref(false);

async function load() {
  loading.value = true;
  errorText.value = '';
  try {
    const data = await api.get('/items/mine');
    items.value = data.items;
  } catch (error) {
    errorText.value = error.message;
  } finally {
    loading.value = false;
  }
}

async function toggleStatus(item) {
  if (actionId.value) return;
  actionId.value = item.id;
  const nextStatus = item.status === 'on_sale' ? 'off_shelf' : 'on_sale';
  try {
    await api.patch(`/items/${item.id}/status`, { status: nextStatus });
    toast.success(nextStatus === 'on_sale' ? '已重新上架' : '已下架，不会被其他同学看到');
    await load();
  } catch (error) {
    toast.error(error.message);
  } finally {
    actionId.value = null;
  }
}

async function confirmDelete() {
  if (!deleteTarget.value || deleting.value) return;
  deleting.value = true;
  const target = deleteTarget.value;
  try {
    await api.delete(`/items/${target.id}`);
    toast.success('闲置已删除');
    deleteTarget.value = null;
    await load();
  } catch (error) {
    toast.error(error.message);
    deleteTarget.value = null;
  } finally {
    deleting.value = false;
  }
}

onMounted(load);
</script>

<template>
  <div>
    <div v-if="loading" class="space-y-4">
      <div v-for="n in 3" :key="n" class="card-base flex gap-4 p-4">
        <div class="aspect-[4/3] w-36 shrink-0 animate-pulse rounded-2xl bg-ink/5"></div>
        <div class="flex-1 space-y-3 py-2">
          <div class="h-4 w-20 animate-pulse rounded-full bg-ink/5"></div>
          <div class="h-5 w-3/4 animate-pulse rounded-full bg-ink/5"></div>
          <div class="h-6 w-24 animate-pulse rounded-full bg-ink/5"></div>
        </div>
      </div>
    </div>

    <EmptyState
      v-else-if="errorText"
      emoji="🐠"
      title="加载失败"
      :description="errorText"
    >
      <button type="button" class="btn-primary" @click="load">重新加载</button>
    </EmptyState>

    <EmptyState
      v-else-if="!items.length"
      emoji="📦"
      title="还没有发布闲置"
      description="宿舍里用不到的书、台灯、小电器，也许正是另一位同学需要的。"
    >
      <RouterLink to="/publish" class="btn-primary">发布第一件闲置</RouterLink>
    </EmptyState>

    <div v-else class="space-y-4">
      <div v-for="item in items" :key="item.id" class="card-base flex flex-col gap-4 p-4 sm:flex-row">
        <RouterLink
          :to="`/items/${item.id}`"
          class="aspect-[4/3] w-full shrink-0 overflow-hidden rounded-2xl sm:w-40"
        >
          <ItemCover :item="item" />
        </RouterLink>

        <div class="min-w-0 flex-1">
          <div class="flex flex-wrap items-center gap-2">
            <span class="pill" :class="ITEM_STATUS[item.status]?.class">
              {{ ITEM_STATUS[item.status]?.label }}
            </span>
            <span class="text-xs text-ink/40">{{ timeAgo(item.createdAt) }}发布</span>
          </div>
          <RouterLink
            :to="`/items/${item.id}`"
            class="mt-1.5 line-clamp-1 block font-semibold text-ink transition hover:text-jade"
          >
            {{ item.title }}
          </RouterLink>
          <div class="mt-1.5 flex flex-wrap items-baseline gap-x-3 gap-y-1">
            <span class="font-display text-xl font-bold text-jade">{{ formatMoney(item.price) }}</span>
            <span class="text-xs text-ink/40">♥ {{ item.favCount }} · {{ item.views }} 次浏览</span>
          </div>
          <p v-if="item.status === 'reserved'" class="mt-2 text-xs text-amber">
            已被同学预订，等待面交确认。完成后会自动标记为已售出。
          </p>
        </div>

        <div class="flex shrink-0 flex-wrap items-center gap-2 sm:flex-col sm:justify-center">
          <template v-if="!['reserved', 'sold'].includes(item.status)">
            <RouterLink
              :to="{ name: 'publish', query: { id: item.id } }"
              class="btn-secondary !px-4 !py-2 text-xs"
            >
              编辑
            </RouterLink>
            <button
              type="button"
              class="btn-secondary !px-4 !py-2 text-xs"
              :disabled="actionId === item.id"
              @click="toggleStatus(item)"
            >
              {{ item.status === 'on_sale' ? '下架' : '重新上架' }}
            </button>
            <button
              type="button"
              class="btn-ghost !py-2 text-xs text-coral"
              @click="deleteTarget = item"
            >
              删除
            </button>
          </template>
          <RouterLink
            :to="`/items/${item.id}`"
            class="btn-ghost !py-2 text-xs"
          >
            查看详情
          </RouterLink>
        </div>
      </div>
    </div>

    <ConfirmDialog
      :open="Boolean(deleteTarget)"
      title="删除这件闲置？"
      :message="`确认删除「${deleteTarget?.title || ''}」吗？删除后无法恢复，已有的收藏和私信也会一并移除。`"
      confirm-text="确认删除"
      danger
      :loading="deleting"
      @cancel="deleteTarget = null"
      @confirm="confirmDelete"
    />
  </div>
</template>
