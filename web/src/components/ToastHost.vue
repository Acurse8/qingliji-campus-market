<script setup>
import { useToast } from '../composables/toast.js';

const { toasts, removeToast } = useToast();

const styles = {
  success: 'bg-jade text-white',
  error: 'bg-coral text-white',
  info: 'bg-ink text-cream',
};

const icons = {
  success: '✓',
  error: '!',
  info: 'i',
};
</script>

<template>
  <div class="pointer-events-none fixed bottom-6 right-5 z-[120] flex w-[min(22rem,calc(100vw-2.5rem))] flex-col gap-2.5">
    <TransitionGroup name="toast">
      <button
        v-for="toast in toasts"
        :key="toast.id"
        type="button"
        class="pointer-events-auto flex items-start gap-3 rounded-2xl px-4 py-3 text-left text-sm font-medium shadow-xl shadow-ink/20"
        :class="styles[toast.type] || styles.info"
        @click="removeToast(toast.id)"
      >
        <span class="mt-0.5 grid h-5 w-5 shrink-0 place-items-center rounded-full bg-white/20 text-[11px] font-bold">
          {{ icons[toast.type] || 'i' }}
        </span>
        <span class="leading-relaxed">{{ toast.message }}</span>
      </button>
    </TransitionGroup>
  </div>
</template>
