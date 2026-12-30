<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { api } from '../api/http.js';
import {
  CAMPUSES,
  CATEGORIES,
  CONDITIONS,
} from '../constants.js';
import { useAuthStore } from '../stores/auth.js';
import { useToast } from '../composables/toast.js';
import { formatMoney } from '../utils/format.js';
import ItemCard from '../components/ItemCard.vue';
import EmptyState from '../components/EmptyState.vue';

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();
const toast = useToast();

const editingId = computed(() => {
  const id = Number(route.query.id);
  return Number.isFinite(id) && id > 0 ? id : null;
});

const form = reactive({
  title: '',
  description: '',
  price: '',
  originalPrice: '',
  category: 'books',
  condition: 'good',
  campus: '呈贡校区',
  image: '',
});

const loading = ref(false);
const saving = ref(false);
const errorText = ref('');
const loadError = ref('');

const previewItem = computed(() => ({
  id: 'preview',
  title: form.title.trim() || '你的闲置标题会出现在这里',
  description: form.description,
  price: Number(form.price) || 0,
  originalPrice: form.originalPrice ? Number(form.originalPrice) : null,
  category: form.category,
  condition: form.condition,
  campus: form.campus,
  image: form.image.trim() || null,
  sellerNickname: auth.user?.nickname || '我',
  sellerColor: auth.user?.avatarColor || '#1f7a5c',
  createdAt: new Date().toISOString(),
  status: 'on_sale',
  favCount: 0,
}));

function resetForm() {
  Object.assign(form, {
    title: '',
    description: '',
    price: '',
    originalPrice: '',
    category: 'books',
    condition: 'good',
    campus: auth.user?.campus || '呈贡校区',
    image: '',
  });
}

function applyItem(item) {
  form.title = item.title;
  form.description = item.description;
  form.price = String(item.price);
  form.originalPrice = item.originalPrice === null || item.originalPrice === undefined ? '' : String(item.originalPrice);
  form.category = item.category;
  form.condition = item.condition;
  form.campus = item.campus;
  form.image = item.image || '';
}

async function loadForEdit() {
  if (!editingId.value) {
    resetForm();
    return;
  }
  loading.value = true;
  loadError.value = '';
  try {
    const data = await api.get(`/items/${editingId.value}`);
    if (data.item.sellerId !== auth.user.id) {
      loadError.value = '只能编辑自己发布的闲置';
      return;
    }
    if (['reserved', 'sold'].includes(data.item.status)) {
      loadError.value = '这件闲置已被预订或售出，不能再编辑啦';
      return;
    }
    applyItem(data.item);
  } catch (error) {
    loadError.value = error.message;
  } finally {
    loading.value = false;
  }
}

function validate() {
  const title = form.title.trim();
  const description = form.description.trim();
  if (title.length < 2 || title.length > 60) return '标题需要 2—60 个字符';
  if (!form.category) return '请选择物品分类';
  if (!form.condition) return '请选择物品成色';
  if (form.price === '' || Number.isNaN(Number(form.price)) || Number(form.price) < 0) {
    return '请输入正确的价格（不能为负数）';
  }
  if (Number(form.price) > 999999) return '价格太高啦，请检查一下';
  if (form.originalPrice !== '' && (Number.isNaN(Number(form.originalPrice)) || Number(form.originalPrice) < 0)) {
    return '请输入正确的原价，或留空';
  }
  if (!form.campus) return '请选择交易校区';
  if (description.length < 5) return '描述至少写 5 个字，让同学更了解它';
  if (description.length > 1000) return '描述不能超过 1000 个字';
  if (form.image.trim() && !/^https?:\/\//i.test(form.image.trim()) && !form.image.trim().startsWith('/')) {
    return '图片地址需以 http(s):// 或 / 开头';
  }
  return '';
}

async function submit() {
  if (saving.value) return;
  errorText.value = validate();
  if (errorText.value) {
    toast.error(errorText.value);
    return;
  }
  saving.value = true;
  try {
    const payload = {
      title: form.title.trim(),
      description: form.description.trim(),
      price: Number(form.price),
      originalPrice: form.originalPrice === '' ? null : Number(form.originalPrice),
      category: form.category,
      condition: form.condition,
      campus: form.campus,
      image: form.image.trim() || null,
    };
    const data = editingId.value
      ? await api.put(`/items/${editingId.value}`, payload)
      : await api.post('/items', payload);
    toast.success(editingId.value ? '闲置信息已更新' : '发布成功，等同学来发现它吧');
    router.push(`/items/${data.item.id}`);
  } catch (error) {
    errorText.value = error.message;
    toast.error(error.message);
  } finally {
    saving.value = false;
  }
}

watch(
  () => route.query.id,
  () => loadForEdit(),
  { immediate: true },
);

onMounted(() => {
  if (!form.campus) form.campus = auth.user?.campus || '呈贡校区';
});
</script>

<template>
  <div class="container-page py-8 sm:py-12">
    <div class="flex flex-wrap items-end justify-between gap-3">
      <div>
        <p class="section-eyebrow">{{ editingId ? 'Edit listing' : 'Publish' }}</p>
        <h1 class="mt-2 font-display text-3xl font-bold text-ink sm:text-4xl">
          {{ editingId ? '编辑这件闲置' : '让闲置，继续发光' }}
        </h1>
        <p class="mt-2 text-sm text-ink-soft">
          写清楚成色、价格和交易校区，更容易遇到刚好的主人。
        </p>
      </div>
      <RouterLink :to="{ name: 'account', query: { tab: 'items' } }" class="btn-ghost">
        我的发布 →
      </RouterLink>
    </div>

    <div v-if="loadError" class="mt-8">
      <EmptyState emoji="🐠" title="暂时无法编辑" :description="loadError">
        <div class="flex flex-wrap justify-center gap-2">
          <RouterLink :to="{ name: 'account', query: { tab: 'items' } }" class="btn-primary">返回我的发布</RouterLink>
          <RouterLink to="/market" class="btn-secondary">去集市看看</RouterLink>
        </div>
      </EmptyState>
    </div>

    <div v-else class="mt-7 grid gap-8 lg:grid-cols-[1fr_360px]">
      <div class="card-base p-5 sm:p-7">
        <div
          v-if="errorText"
          class="mb-5 rounded-2xl border border-coral/20 bg-coral/10 px-4 py-3 text-sm text-coral"
        >
          {{ errorText }}
        </div>

        <div v-if="loading" class="space-y-4">
          <div class="h-11 w-full animate-pulse rounded-2xl bg-ink/5"></div>
          <div class="grid grid-cols-3 gap-3">
            <div v-for="n in 6" :key="n" class="h-16 animate-pulse rounded-2xl bg-ink/5"></div>
          </div>
          <div class="h-28 w-full animate-pulse rounded-2xl bg-ink/5"></div>
        </div>

        <form v-else class="space-y-7" @submit.prevent="submit">
          <section>
            <h2 class="text-sm font-bold text-ink">1. 基本信息</h2>
            <div class="mt-4">
              <label class="label-base" for="pub-title">标题</label>
              <input
                id="pub-title"
                v-model="form.title"
                type="text"
                maxlength="60"
                class="input-base"
                placeholder="例如：高等数学（同济第七版）上下册"
              />
              <p class="mt-1.5 text-right text-[11px] text-ink/35">{{ form.title.length }} / 60</p>
            </div>

            <div class="mt-3">
              <p class="label-base">物品分类</p>
              <div class="grid grid-cols-3 gap-2 sm:grid-cols-4">
                <button
                  v-for="category in CATEGORIES"
                  :key="category.key"
                  type="button"
                  class="rounded-2xl border px-2 py-3 text-center transition"
                  :class="
                    form.category === category.key
                      ? 'border-jade bg-jade/10 text-jade shadow-sm'
                      : 'border-ink/10 bg-white/60 text-ink-soft hover:border-jade/30'
                  "
                  @click="form.category = category.key"
                >
                  <span class="block text-xl">{{ category.emoji }}</span>
                  <span class="mt-1 block text-xs font-semibold">{{ category.name }}</span>
                </button>
              </div>
            </div>

            <div class="mt-4">
              <p class="label-base">成色</p>
              <div class="flex flex-wrap gap-2">
                <button
                  v-for="condition in CONDITIONS"
                  :key="condition.key"
                  type="button"
                  class="rounded-full border px-4 py-2 text-sm font-medium transition"
                  :class="
                    form.condition === condition.key
                      ? 'border-jade bg-jade text-white shadow-sm'
                      : 'border-ink/10 bg-white/60 text-ink-soft hover:border-jade/30'
                  "
                  @click="form.condition = condition.key"
                >
                  {{ condition.name }}
                </button>
              </div>
            </div>

            <div class="mt-4 grid gap-4 sm:grid-cols-3">
              <div>
                <label class="label-base" for="pub-price">价格（元）</label>
                <input
                  id="pub-price"
                  v-model="form.price"
                  type="number"
                  min="0"
                  step="0.01"
                  class="input-base"
                  placeholder="0 表示赠送"
                />
              </div>
              <div>
                <label class="label-base" for="pub-original">原价（选填）</label>
                <input
                  id="pub-original"
                  v-model="form.originalPrice"
                  type="number"
                  min="0"
                  step="0.01"
                  class="input-base"
                  placeholder="购入时多少钱"
                />
              </div>
              <div>
                <label class="label-base" for="pub-campus">交易校区</label>
                <select id="pub-campus" v-model="form.campus" class="input-base">
                  <option v-for="campus in CAMPUSES" :key="campus" :value="campus">{{ campus }}</option>
                </select>
              </div>
            </div>
          </section>

          <section class="border-t border-ink/5 pt-6">
            <h2 class="text-sm font-bold text-ink">2. 物品描述</h2>
            <label class="label-base mt-4" for="pub-description">介绍它的故事和现状</label>
            <textarea
              id="pub-description"
              v-model="form.description"
              rows="7"
              maxlength="1000"
              class="input-base resize-none"
              placeholder="写清楚使用时长、成色细节、配件、交易方式等。例如：大一时买的，笔记可以擦掉，内页完整，呈贡校区可当面交易。"
            ></textarea>
            <p class="mt-1.5 text-right text-[11px] text-ink/35">{{ form.description.length }} / 1000</p>
          </section>

          <section class="border-t border-ink/5 pt-6">
            <h2 class="text-sm font-bold text-ink">3. 物品图片（选填）</h2>
            <label class="label-base mt-4" for="pub-image">图片地址</label>
            <input
              id="pub-image"
              v-model="form.image"
              type="url"
              class="input-base"
              placeholder="https://example.com/photo.jpg"
            />
            <p class="mt-2 text-xs leading-relaxed text-ink/45">
              留空时会自动使用分类风格的封面图，也可以粘贴一张图片链接（http/https 开头）。</p>
          </section>

          <div class="flex flex-wrap items-center gap-3 border-t border-ink/5 pt-6">
            <button type="submit" class="btn-primary !px-7 !py-3" :disabled="saving">
              {{ saving ? '发布中…' : editingId ? '保存修改' : '发布闲置' }}
            </button>
            <button type="button" class="btn-secondary" :disabled="saving" @click="router.back()">
              取消
            </button>
            <span class="text-xs text-ink/40">发布后可在个人中心随时编辑、下架或查看订单</span>
          </div>
        </form>
      </div>

      <aside class="hidden lg:block">
        <div class="sticky top-24 space-y-4">
          <div>
            <p class="section-eyebrow">Live preview</p>
            <h2 class="mt-1.5 font-display text-xl font-bold text-ink">卡片预览</h2>
          </div>
          <div class="pointer-events-none">
            <ItemCard :item="previewItem" />
          </div>
          <div class="card-base p-4">
            <p class="text-sm font-semibold text-ink">发布小贴士</p>
            <ul class="mt-2.5 space-y-1.5 text-xs leading-relaxed text-ink-soft">
              <li>· 标题写清品类和型号，更容易被搜到</li>
              <li>· 如实描述使用痕迹，减少沟通成本</li>
              <li>· 价格可以写整数，也可以精确到小数</li>
              <li>· 建议约在图书馆、食堂等公共区域面交</li>
            </ul>
          </div>
          <div class="rounded-3xl bg-jade-dark p-5 text-cream">
            <p class="font-display text-lg font-bold">当前价格</p>
            <p class="mt-1 font-display text-3xl font-bold text-amber">{{ formatMoney(previewItem.price) }}</p>
            <p class="mt-2 text-xs leading-relaxed text-cream/55">预览会随着填写实时更新，最终以提交为准。</p>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>
