<script setup>
import UiModal from './UiModal.vue';

defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, default: '确认操作' },
  message: { type: String, default: '' },
  confirmText: { type: String, default: '确认' },
  cancelText: { type: String, default: '取消' },
  danger: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
});

defineEmits(['confirm', 'cancel']);
</script>

<template>
  <UiModal :open="open" :title="title" max-width="max-w-md" @close="$emit('cancel')">
    <p class="text-sm leading-relaxed text-ink-soft">{{ message }}</p>
    <template #footer>
      <button type="button" class="btn-secondary" :disabled="loading" @click="$emit('cancel')">
        {{ cancelText }}
      </button>
      <button
        type="button"
        :class="danger ? 'btn-danger' : 'btn-primary'"
        :disabled="loading"
        @click="$emit('confirm')"
      >
        {{ loading ? '处理中…' : confirmText }}
      </button>
    </template>
  </UiModal>
</template>
