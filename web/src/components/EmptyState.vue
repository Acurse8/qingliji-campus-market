<script setup>
defineProps({
  emoji: { type: String, default: '🐟' },
  title: { type: String, default: '这里空空的' },
  description: { type: String, default: '还没有找到想要的内容，换个条件再试试吧。' },
});
</script>

<template>
  <div class="card-base flex flex-col items-center justify-center px-6 py-16 text-center">
    <div class="grid h-16 w-16 place-items-center rounded-full bg-jade/10 text-3xl">{{ emoji }}</div>
    <h3 class="mt-4 font-display text-xl font-bold text-ink">{{ title }}</h3>
    <p class="mt-2 max-w-sm text-sm leading-relaxed text-ink-soft">{{ description }}</p>
    <div v-if="$slots.default" class="mt-5">
      <slot />
    </div>
  </div>
</template>
