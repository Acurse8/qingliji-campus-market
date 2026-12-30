<script setup>
import { computed, onMounted, ref } from 'vue';
import { api } from '../../api/http.js';
import { useToast } from '../../composables/toast.js';
import { formatMoney, timeAgo } from '../../utils/format.js';
import ChatPanel from '../ChatPanel.vue';
import ItemCover from '../ItemCover.vue';
import EmptyState from '../EmptyState.vue';

const toast = useToast();
const conversations = ref([]);
const loading = ref(true);
const errorText = ref('');
const selectedKey = ref('');
const mobileOpen = ref(false);

function keyOf(conversation) {
  return `${conversation.itemId}:${conversation.peer.id}`;
}

const selected = computed(
  () => conversations.value.find((conversation) => keyOf(conversation) === selectedKey.value) || null,
);

async function load() {
  loading.value = true;
  errorText.value = '';
  try {
    const data = await api.get('/messages/conversations');
    conversations.value = data.conversations;
    if (!conversations.value.some((conversation) => keyOf(conversation) === selectedKey.value)) {
      selectedKey.value = conversations.value.length ? keyOf(conversations.value[0]) : '';
      mobileOpen.value = false;
    }
  } catch (error) {
    errorText.value = error.message;
  } finally {
    loading.value = false;
  }
}

function selectConversation(conversation) {
  selectedKey.value = keyOf(conversation);
  conversation.unread = 0;
  mobileOpen.value = true;
}

async function refreshConversations() {
  try {
    const data = await api.get('/messages/conversations');
    conversations.value = data.conversations;
    if (!conversations.value.some((conversation) => keyOf(conversation) === selectedKey.value)) {
      selectedKey.value = conversations.value.length ? keyOf(conversations.value[0]) : '';
    }
  } catch (error) {
    toast.error(error.message);
  }
}

onMounted(load);
</script>

<template>
  <div>
    <div v-if="loading" class="grid gap-5 lg:grid-cols-[320px_1fr]">
      <div class="space-y-2">
        <div v-for="n in 3" :key="n" class="h-20 animate-pulse rounded-2xl bg-ink/5"></div>
      </div>
      <div class="card-base h-[30rem] animate-pulse bg-ink/5"></div>
    </div>

    <EmptyState
      v-else-if="errorText"
      emoji="🐠"
      title="会话加载失败"
      :description="errorText"
    >
      <button type="button" class="btn-primary" @click="load">重新加载</button>
    </EmptyState>

    <EmptyState
      v-else-if="!conversations.length"
      emoji="💬"
      title="还没有私信会话"
      description="在物品详情页点「私信卖家」，就可以围绕这件闲置聊一聊。"
    >
      <RouterLink to="/market" class="btn-primary">去集市看看</RouterLink>
    </EmptyState>

    <div v-else class="grid gap-5 lg:grid-cols-[320px_1fr]">
      <!-- Conversation list -->
      <div class="space-y-2" :class="mobileOpen ? 'hidden lg:block' : 'block'">
        <div class="mb-3 flex items-center justify-between px-1">
          <p class="text-xs text-ink/45">共 {{ conversations.length }} 个会话</p>
          <button type="button" class="text-xs font-semibold text-jade hover:underline" @click="load">
            刷新
          </button>
        </div>
        <button
          v-for="conversation in conversations"
          :key="keyOf(conversation)"
          type="button"
          class="w-full rounded-3xl border p-3.5 text-left transition"
          :class="
            selectedKey === keyOf(conversation)
              ? 'border-jade/25 bg-jade/5 shadow-sm'
              : 'border-ink/5 bg-white/60 hover:border-jade/20 hover:bg-white'
          "
          @click="selectConversation(conversation)"
        >
          <div class="flex items-center gap-2.5">
            <span
              class="grid h-9 w-9 shrink-0 place-items-center rounded-full text-xs font-bold text-white"
              :style="{ backgroundColor: conversation.peer.avatarColor || '#1f7a5c' }"
            >
              {{ conversation.peer.nickname.slice(0, 1) }}
            </span>
            <div class="min-w-0 flex-1">
              <div class="flex items-center justify-between gap-2">
                <p class="truncate text-sm font-semibold text-ink">{{ conversation.peer.nickname }}</p>
                <span class="shrink-0 text-[10px] text-ink/35">{{ timeAgo(conversation.updatedAt) }}</span>
              </div>
              <p class="mt-0.5 truncate text-[11px] text-ink/45">{{ conversation.item.title }}</p>
            </div>
            <span
              v-if="conversation.unread > 0"
              class="grid h-5 min-w-5 shrink-0 place-items-center rounded-full bg-coral px-1 text-[10px] font-bold text-white"
            >
              {{ conversation.unread }}
            </span>
          </div>
          <p class="mt-2 line-clamp-1 text-xs text-ink-soft">
            <span v-if="conversation.lastFromMe" class="text-ink/35">我：</span>
            {{ conversation.lastMessage }}
          </p>
        </button>
      </div>

      <!-- Chat -->
      <div :class="mobileOpen ? 'block' : 'hidden lg:block'">
        <div v-if="selected" class="flex h-full flex-col gap-3">
          <div class="card-base flex items-center gap-3 p-3.5">
            <button
              type="button"
              class="btn-ghost !px-2 !py-1 text-xs lg:hidden"
              @click="mobileOpen = false"
            >
              ← 返回
            </button>
            <div class="h-14 w-20 shrink-0 overflow-hidden rounded-xl">
              <ItemCover :item="selected.item" />
            </div>
            <div class="min-w-0 flex-1">
              <RouterLink
                :to="`/items/${selected.itemId}`"
                class="line-clamp-1 text-sm font-semibold text-ink transition hover:text-jade"
              >
                {{ selected.item.title }}
              </RouterLink>
              <p class="mt-0.5 font-display text-base font-bold text-jade">
                {{ formatMoney(selected.item.price) }}
              </p>
            </div>
            <RouterLink
              :to="`/items/${selected.itemId}`"
              class="hidden shrink-0 text-xs font-semibold text-jade hover:underline sm:block"
            >
              查看物品 →
            </RouterLink>
          </div>
          <div class="h-[32rem]">
            <ChatPanel
              :item-id="selected.itemId"
              :peer="selected.peer"
              @sent="refreshConversations"
            />
          </div>
        </div>
        <div v-else class="card-base flex h-[30rem] items-center justify-center text-sm text-ink/40">
          选择一个会话开始聊天
        </div>
      </div>
    </div>
  </div>
</template>
