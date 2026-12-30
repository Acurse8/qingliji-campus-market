<script setup>
import { computed, ref, watch } from 'vue';
import { CATEGORY_MAP } from '../constants.js';

const props = defineProps({
  item: { type: Object, required: true },
});

const failed = ref(false);
const category = computed(() => CATEGORY_MAP[props.item?.category] || CATEGORY_MAP.other);

watch(
  () => props.item?.image,
  () => {
    failed.value = false;
  },
);
</script>

<template>
  <div class="relative h-full w-full overflow-hidden" :style="{ background: category.bg }">
    <template v-if="item.image && !failed">
      <img
        :src="item.image"
        :alt="item.title"
        class="h-full w-full object-cover"
        loading="lazy"
        @error="failed = true"
      />
    </template>
    <template v-else>
      <div class="absolute -right-8 -top-10 h-36 w-36 rounded-full bg-white/35"></div>
      <div class="absolute -bottom-12 -left-8 h-32 w-32 rounded-full bg-white/30"></div>
      <div class="absolute left-1/2 top-1/2 h-24 w-24 -translate-x-1/2 -translate-y-1/2 rounded-full bg-white/25"></div>
      <div class="relative flex h-full w-full flex-col items-center justify-center gap-2">
        <span class="text-4xl drop-shadow-sm sm:text-5xl">{{ category.emoji }}</span>
        <span
          class="rounded-full bg-white/65 px-2.5 py-0.5 text-[11px] font-semibold text-ink/65 backdrop-blur"
        >
          {{ category.name }}
        </span>
      </div>
    </template>
    <div class="pointer-events-none absolute inset-0 bg-gradient-to-t from-ink/10 via-transparent to-white/10"></div>
  </div>
</template>
