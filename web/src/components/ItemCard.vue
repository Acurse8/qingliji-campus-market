<script setup>
import { computed } from 'vue';
import ItemCover from './ItemCover.vue';
import { CONDITION_MAP, ITEM_STATUS } from '../constants.js';
import { formatMoney, timeAgo } from '../utils/format.js';

const props = defineProps({
  item: { type: Object, required: true },
  showStatus: { type: Boolean, default: true },
});

const condition = computed(() => CONDITION_MAP[props.item.condition] || { short: '成色良好' });
const status = computed(() => ITEM_STATUS[props.item.status] || ITEM_STATUS.on_sale);
</script>

<template>
  <RouterLink
    :to="`/items/${item.id}`"
    class="card-base group block overflow-hidden transition duration-300 hover:-translate-y-1.5 hover:shadow-[0_24px_50px_-26px_rgba(20,60,50,0.5)]"
  >
    <div class="relative aspect-[4/3] overflow-hidden">
      <div class="h-full w-full transition duration-500 group-hover:scale-[1.03]">
        <ItemCover :item="item" />
      </div>
      <div v-if="showStatus && item.status !== 'on_sale'" class="absolute left-3 top-3">
        <span class="pill shadow-sm" :class="status.class">{{ status.label }}</span>
      </div>
      <div
        class="absolute right-3 top-3 flex items-center gap-1 rounded-full bg-white/80 px-2 py-1 text-[11px] font-semibold text-ink-soft backdrop-blur"
      >
        <span class="text-coral">♥</span>{{ item.favCount ?? 0 }}
      </div>
    </div>

    <div class="space-y-2.5 p-4">
      <h3 class="line-clamp-2 text-sm font-semibold leading-snug text-ink transition group-hover:text-jade">
        {{ item.title }}
      </h3>
      <div class="flex items-baseline gap-2">
        <span class="font-display text-2xl font-bold text-jade">{{ formatMoney(item.price) }}</span>
        <span v-if="item.originalPrice" class="text-xs text-ink/35 line-through">
          ¥{{ item.originalPrice }}
        </span>
      </div>
      <div class="flex flex-wrap items-center gap-1.5 text-[11px] text-ink-soft">
        <span class="rounded-full bg-ink/5 px-2 py-0.5">{{ condition.short }}</span>
        <span class="rounded-full bg-ink/5 px-2 py-0.5">{{ item.campus }}</span>
      </div>
      <div class="flex items-center justify-between gap-2 text-[11px] text-ink/45">
        <span class="flex min-w-0 items-center gap-1.5">
          <span
            class="grid h-5 w-5 shrink-0 place-items-center rounded-full text-[10px] font-bold text-white"
            :style="{ backgroundColor: item.sellerColor || '#1f7a5c' }"
          >
            {{ (item.sellerNickname || '同').slice(0, 1) }}
          </span>
          <span class="truncate">{{ item.sellerNickname || '同学' }}</span>
        </span>
        <span class="shrink-0">{{ timeAgo(item.createdAt) }}</span>
      </div>
    </div>
  </RouterLink>
</template>
