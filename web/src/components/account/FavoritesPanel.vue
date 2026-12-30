<script setup>
import { onMounted, ref } from 'vue';
import { api } from '../../api/http.js';
import ItemCard from '../ItemCard.vue';
import EmptyState from '../EmptyState.vue';

const items = ref([]);
const loading = ref(true);
const errorText = ref('');

async function load() {
  loading.value = true;
  errorText.value = '';
  try {
    const data = await api.get('/favorites');
    items.value = data.items;
  } catch (error) {
    errorText.value = error.message;
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<template>
  <div>
    <div v-if="loading" class="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
      <div v-for="n in 4" :key="n" class="card-base overflow-hidden">
        <div class="aspect-[4/3] animate-pulse bg-ink/5"></div>
        <div class="space-y-3 p-4">
          <div class="h-4 w-4/5 animate-pulse rounded-full bg-ink/5"></div>
          <div class="h-6 w-1/3 animate-pulse rounded-full bg-ink/5"></div>
        </div>
      </div>
    </div>

    <EmptyState
      v-else-if="errorText"
      emoji="🐠"
      title="收藏加载失败"
      :description="errorText"
    >
      <button type="button" class="btn-primary" @click="load">重新加载</button>
    </EmptyState>

    <EmptyState
      v-else-if="!items.length"
      emoji="♡"
      title="还没有收藏任何闲置"
      description="逛集市时点一下爱心，心动的宝贝就会出现在这里。"
    >
      <RouterLink to="/market" class="btn-primary">去集市逛逛</RouterLink>
    </EmptyState>

    <div v-else>
      <p class="mb-4 text-xs text-ink/45">共收藏了 {{ items.length }} 件闲置</p>
      <div class="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-4">
        <ItemCard v-for="item in items" :key="item.id" :item="item" />
      </div>
    </div>
  </div>
</template>
