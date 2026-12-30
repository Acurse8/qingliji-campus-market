<script setup>
import { reactive, ref, watch } from 'vue';
import { CAMPUSES } from '../../constants.js';
import { useAuthStore } from '../../stores/auth.js';
import { useToast } from '../../composables/toast.js';
import { formatDate } from '../../utils/format.js';

const auth = useAuthStore();
const toast = useToast();

const form = reactive({
  nickname: auth.user?.nickname || '',
  campus: auth.user?.campus || '呈贡校区',
  contact: auth.user?.contact || '',
});

const saving = ref(false);
const errorText = ref('');

watch(
  () => auth.user,
  (user) => {
    if (!user) return;
    form.nickname = user.nickname;
    form.campus = user.campus;
    form.contact = user.contact || '';
  },
  { deep: true },
);

async function save() {
  if (saving.value) return;
  errorText.value = '';
  const nickname = form.nickname.trim();
  if (nickname.length < 2 || nickname.length > 16) {
    errorText.value = '昵称需为 2—16 个字符';
    return;
  }
  if (form.contact.trim().length > 40) {
    errorText.value = '联系方式不能超过 40 个字符';
    return;
  }
  saving.value = true;
  try {
    await auth.updateProfile({
      nickname,
      campus: form.campus,
      contact: form.contact.trim(),
    });
    toast.success('个人资料已更新');
  } catch (error) {
    errorText.value = error.message;
    toast.error(error.message);
  } finally {
    saving.value = false;
  }
}
</script>

<template>
  <div class="grid gap-6 lg:grid-cols-[1fr_320px]">
    <form class="card-base p-5 sm:p-7" @submit.prevent="save">
      <h2 class="font-display text-xl font-bold text-ink">个人资料</h2>
      <p class="mt-1.5 text-sm text-ink-soft">这些信息会展示给与你交易的同学。</p>

      <div
        v-if="errorText"
        class="mt-5 rounded-2xl border border-coral/20 bg-coral/10 px-4 py-3 text-sm text-coral"
      >
        {{ errorText }}
      </div>

      <div class="mt-6 grid gap-4 sm:grid-cols-2">
        <div>
          <label class="label-base" for="profile-nickname">昵称</label>
          <input
            id="profile-nickname"
            v-model="form.nickname"
            type="text"
            maxlength="16"
            class="input-base"
          />
        </div>
        <div>
          <label class="label-base" for="profile-campus">常驻校区</label>
          <select id="profile-campus" v-model="form.campus" class="input-base">
            <option v-for="campus in CAMPUSES" :key="campus" :value="campus">{{ campus }}</option>
          </select>
        </div>
      </div>

      <div class="mt-4">
        <label class="label-base" for="profile-contact">联系方式（选填）</label>
        <input
          id="profile-contact"
          v-model="form.contact"
          type="text"
          maxlength="40"
          class="input-base"
          placeholder="微信号 / QQ / 手机号"
        />
        <p class="mt-1.5 text-xs text-ink/40">登录后的同学可在物品详情页看到卖家留下的联系方式。</p>
      </div>

      <div class="mt-6 flex flex-wrap items-center gap-3 border-t border-ink/5 pt-5">
        <button type="submit" class="btn-primary" :disabled="saving">
          {{ saving ? '保存中…' : '保存修改' }}
        </button>
        <span class="text-xs text-ink/40">用户名不可修改：{{ auth.user?.username }}</span>
      </div>
    </form>

    <aside class="space-y-4">
      <div class="card-base p-5">
        <div class="flex items-center gap-3">
          <span
            class="grid h-14 w-14 place-items-center rounded-2xl text-lg font-bold text-white"
            :style="{ backgroundColor: auth.user?.avatarColor || '#1f7a5c' }"
          >
            {{ (auth.user?.nickname || '我').slice(0, 1) }}
          </span>
          <div class="min-w-0">
            <p class="truncate font-display text-lg font-bold text-ink">{{ auth.user?.nickname }}</p>
            <p class="mt-0.5 text-xs text-ink/45">@{{ auth.user?.username }}</p>
          </div>
        </div>
        <dl class="mt-5 space-y-2.5 text-sm">
          <div class="flex justify-between gap-4">
            <dt class="text-ink/45">账号角色</dt>
            <dd class="font-semibold text-ink">{{ auth.isAdmin ? '管理员' : '校园同学' }}</dd>
          </div>
          <div class="flex justify-between gap-4">
            <dt class="text-ink/45">常驻校区</dt>
            <dd class="font-semibold text-ink">{{ auth.user?.campus }}</dd>
          </div>
          <div class="flex justify-between gap-4">
            <dt class="text-ink/45">注册时间</dt>
            <dd class="font-semibold text-ink">{{ formatDate(auth.user?.createdAt) }}</dd>
          </div>
        </dl>
      </div>
      <div class="rounded-3xl bg-jade-dark p-5 text-cream">
        <p class="font-display text-lg font-bold">让交易更顺利的小建议</p>
        <ul class="mt-2.5 space-y-1.5 text-xs leading-relaxed text-cream/60">
          <li>· 留一个常用的联系方式，方便对方约面交</li>
          <li>· 描述里写清物品瑕疵，减少来回确认</li>
          <li>· 交易完成后再把宝贝标记为已售出</li>
        </ul>
      </div>
    </aside>
  </div>
</template>
