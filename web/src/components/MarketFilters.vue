<script setup>
import { CATEGORIES, CAMPUSES, CONDITIONS } from '../constants.js';

const props = defineProps({
  filters: { type: Object, required: true },
  categories: { type: Array, default: () => [] },
});

const emit = defineEmits(['change', 'reset']);

function categoryCount(key) {
  return props.categories.find((item) => item.key === key)?.count ?? 0;
}
</script>

<template>
  <div class="space-y-6">
    <div>
      <div class="flex items-center justify-between">
        <p class="text-xs font-bold uppercase tracking-[0.16em] text-ink/45">物品分类</p>
        <button
          v-if="filters.category || filters.condition || filters.campus || filters.q"
          type="button"
          class="text-xs font-semibold text-jade hover:underline"
          @click="emit('reset')"
        >
          清空筛选
        </button>
      </div>
      <div class="mt-3 space-y-1">
        <button
          type="button"
          class="flex w-full items-center justify-between rounded-2xl px-3 py-2 text-left text-sm transition"
          :class="!filters.category ? 'bg-jade text-white shadow-sm' : 'text-ink-soft hover:bg-jade/10 hover:text-jade'"
          @click="emit('change', { category: '' })"
        >
          <span>全部闲置</span>
          <span class="text-[11px] opacity-70">{{ categories.reduce((sum, item) => sum + item.count, 0) }}</span>
        </button>
        <button
          v-for="category in CATEGORIES"
          :key="category.key"
          type="button"
          class="flex w-full items-center justify-between rounded-2xl px-3 py-2 text-left text-sm transition"
          :class="
            filters.category === category.key
              ? 'bg-jade text-white shadow-sm'
              : 'text-ink-soft hover:bg-jade/10 hover:text-jade'
          "
          @click="emit('change', { category: category.key })"
        >
          <span class="flex items-center gap-2">
            <span>{{ category.emoji }}</span>{{ category.name }}
          </span>
          <span class="text-[11px] opacity-70">{{ categoryCount(category.key) }}</span>
        </button>
      </div>
    </div>

    <div>
      <p class="text-xs font-bold uppercase tracking-[0.16em] text-ink/45">成色</p>
      <div class="mt-3 flex flex-wrap gap-2">
        <button
          type="button"
          class="rounded-full border px-3 py-1.5 text-xs font-medium transition"
          :class="
            !filters.condition
              ? 'border-jade bg-jade/10 text-jade'
              : 'border-ink/10 bg-white/60 text-ink-soft hover:border-jade/30'
          "
          @click="emit('change', { condition: '' })"
        >
          不限
        </button>
        <button
          v-for="condition in CONDITIONS"
          :key="condition.key"
          type="button"
          class="rounded-full border px-3 py-1.5 text-xs font-medium transition"
          :class="
            filters.condition === condition.key
              ? 'border-jade bg-jade/10 text-jade'
              : 'border-ink/10 bg-white/60 text-ink-soft hover:border-jade/30'
          "
          @click="emit('change', { condition: condition.key })"
        >
          {{ condition.name }}
        </button>
      </div>
    </div>

    <div>
      <p class="text-xs font-bold uppercase tracking-[0.16em] text-ink/45">交易校区</p>
      <div class="mt-3 flex flex-wrap gap-2">
        <button
          type="button"
          class="rounded-full border px-3 py-1.5 text-xs font-medium transition"
          :class="
            !filters.campus
              ? 'border-jade bg-jade/10 text-jade'
              : 'border-ink/10 bg-white/60 text-ink-soft hover:border-jade/30'
          "
          @click="emit('change', { campus: '' })"
        >
          不限
        </button>
        <button
          v-for="campus in CAMPUSES"
          :key="campus"
          type="button"
          class="rounded-full border px-3 py-1.5 text-xs font-medium transition"
          :class="
            filters.campus === campus
              ? 'border-jade bg-jade/10 text-jade'
              : 'border-ink/10 bg-white/60 text-ink-soft hover:border-jade/30'
          "
          @click="emit('change', { campus })"
        >
          {{ campus }}
        </button>
      </div>
    </div>

    <div class="rounded-2xl bg-jade/5 p-4">
      <p class="text-sm font-semibold text-ink">第一次在青鲤集交易？</p>
      <p class="mt-1.5 text-xs leading-relaxed text-ink-soft">
        优先约在校内公共区域面交，当面检查物品再确认，不要提前向陌生链接转账。
      </p>
    </div>
  </div>
</template>
