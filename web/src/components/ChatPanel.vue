<script setup>
import { nextTick, onMounted, ref, watch } from 'vue';
import { api } from '../api/http.js';
import { useAuthStore } from '../stores/auth.js';
import { useToast } from '../composables/toast.js';
import { formatTime } from '../utils/format.js';

const props = defineProps({
  itemId: { type: [Number, String], required: true },
  peer: { type: Object, required: true },
});

const emit = defineEmits(['sent']);

const auth = useAuthStore();
const toast = useToast();
const messages = ref([]);
const loading = ref(false);
const sending = ref(false);
const content = ref('');
const errorText = ref('');
const scrollRef = ref(null);

function scrollToBottom() {
  nextTick(() => {
    if (scrollRef.value) scrollRef.value.scrollTop = scrollRef.value.scrollHeight;
  });
}

async function load() {
  if (!props.peer?.id) return;
  loading.value = true;
  errorText.value = '';
  try {
    const data = await api.get(`/messages?itemId=${props.itemId}&peerId=${props.peer.id}`);
    messages.value = data.messages;
    scrollToBottom();
  } catch (error) {
    errorText.value = error.message;
  } finally {
    loading.value = false;
  }
}

async function send() {
  const text = content.value.trim();
  if (!text || sending.value) return;
  sending.value = true;
  try {
    const data = await api.post('/messages', {
      itemId: Number(props.itemId),
      receiverId: props.peer.id,
      content: text,
    });
    messages.value = [...messages.value, data.message];
    content.value = '';
    scrollToBottom();
    emit('sent');
  } catch (error) {
    toast.error(error.message);
  } finally {
    sending.value = false;
  }
}

watch(
  () => [props.itemId, props.peer?.id],
  () => {
    messages.value = [];
    load();
  },
);

onMounted(load);
</script>

<template>
  <div class="flex h-full min-h-[22rem] flex-col overflow-hidden rounded-3xl border border-ink/5 bg-white/70">
    <div class="flex items-center gap-2.5 border-b border-ink/5 px-4 py-3">
      <span
        class="grid h-8 w-8 place-items-center rounded-full text-xs font-bold text-white"
        :style="{ backgroundColor: peer.avatarColor || '#1f7a5c' }"
      >
        {{ (peer.nickname || '对').slice(0, 1) }}
      </span>
      <div class="min-w-0">
        <p class="truncate text-sm font-semibold">{{ peer.nickname }}</p>
        <p class="text-[11px] text-ink/45">与 TA 聊聊这件闲置</p>
      </div>
    </div>

    <div ref="scrollRef" class="min-h-0 flex-1 space-y-3 overflow-y-auto px-4 py-4">
      <div v-if="loading" class="space-y-3">
        <div class="h-10 w-2/3 animate-pulse rounded-2xl bg-ink/5"></div>
        <div class="ml-auto h-10 w-1/2 animate-pulse rounded-2xl bg-ink/5"></div>
      </div>
      <p v-else-if="errorText" class="rounded-2xl bg-coral/10 px-3 py-2 text-xs text-coral">
        {{ errorText }}
        <button type="button" class="ml-2 underline" @click="load">重试</button>
      </p>
      <div
        v-else-if="!messages.length"
        class="flex h-full flex-col items-center justify-center gap-2 py-8 text-center"
      >
        <span class="text-3xl">💬</span>
        <p class="text-sm font-semibold text-ink">还没有消息</p>
        <p class="text-xs text-ink/45">礼貌问一句，也许就遇见下一位主人啦</p>
      </div>
      <template v-else>
        <div
          v-for="message in messages"
          :key="message.id"
          class="flex"
          :class="message.senderId === auth.user?.id ? 'justify-end' : 'justify-start'"
        >
          <div
            class="max-w-[80%] rounded-2xl px-3.5 py-2.5 text-sm leading-relaxed shadow-sm"
            :class="
              message.senderId === auth.user?.id
                ? 'rounded-br-md bg-jade text-white'
                : 'rounded-bl-md border border-ink/5 bg-white text-ink'
            "
          >
            <p class="whitespace-pre-wrap break-words">{{ message.content }}</p>
            <p
              class="mt-1 text-right text-[10px]"
              :class="message.senderId === auth.user?.id ? 'text-white/60' : 'text-ink/35'"
            >
              {{ formatTime(message.createdAt) }}
            </p>
          </div>
        </div>
      </template>
    </div>

    <form class="flex items-end gap-2 border-t border-ink/5 p-3" @submit.prevent="send">
      <textarea
        v-model="content"
        rows="1"
        maxlength="500"
        class="input-base max-h-28 min-h-[2.75rem] flex-1 resize-none !rounded-2xl !py-2.5"
        placeholder="说点什么…（Enter 发送）"
        @keydown.enter.exact.prevent="send"
      ></textarea>
      <button type="submit" class="btn-primary !px-4 !py-2.5" :disabled="sending || !content.trim()">
        {{ sending ? '…' : '发送' }}
      </button>
    </form>
  </div>
</template>
