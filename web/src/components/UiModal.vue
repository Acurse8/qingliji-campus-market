<script setup>
import { onBeforeUnmount, watch } from 'vue';

const props = defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, default: '' },
  subtitle: { type: String, default: '' },
  maxWidth: { type: String, default: 'max-w-lg' },
});

const emit = defineEmits(['close']);

function close() {
  emit('close');
}

function onKeydown(event) {
  if (event.key === 'Escape') close();
}

watch(
  () => props.open,
  (open) => {
    if (open) {
      document.body.style.overflow = 'hidden';
      window.addEventListener('keydown', onKeydown);
    } else {
      document.body.style.overflow = '';
      window.removeEventListener('keydown', onKeydown);
    }
  },
);

onBeforeUnmount(() => {
  document.body.style.overflow = '';
  window.removeEventListener('keydown', onKeydown);
});
</script>

<template>
  <Teleport to="body">
    <Transition name="fade">
      <div
        v-if="open"
        class="fixed inset-0 z-[90] flex items-end justify-center bg-ink/45 p-4 backdrop-blur-sm sm:items-center"
        @click.self="close"
      >
        <div
          class="card-base relative max-h-[90vh] w-full overflow-y-auto bg-paper p-6 shadow-2xl sm:p-7"
          :class="maxWidth"
          role="dialog"
          aria-modal="true"
        >
          <button
            type="button"
            class="absolute right-4 top-4 grid h-8 w-8 place-items-center rounded-full text-lg text-ink/40 transition hover:bg-ink/5 hover:text-ink"
            aria-label="关闭"
            @click="close"
          >
            ✕
          </button>
          <header v-if="title || $slots.header" class="pr-8">
            <slot name="header">
              <h2 class="font-display text-xl font-bold text-ink">{{ title }}</h2>
              <p v-if="subtitle" class="mt-1.5 text-sm leading-relaxed text-ink-soft">{{ subtitle }}</p>
            </slot>
          </header>
          <div :class="title || $slots.header ? 'mt-5' : ''">
            <slot />
          </div>
          <footer v-if="$slots.footer" class="mt-6 flex flex-wrap items-center justify-end gap-2">
            <slot name="footer" />
          </footer>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>
