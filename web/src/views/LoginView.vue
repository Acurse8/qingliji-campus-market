<script setup>
import { reactive, ref } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import AuthShell from '../components/AuthShell.vue';
import { useAuthStore } from '../stores/auth.js';
import { useToast } from '../composables/toast.js';

const auth = useAuthStore();
const route = useRoute();
const router = useRouter();
const toast = useToast();

const form = reactive({ username: '', password: '' });
const loading = ref(false);
const errorText = ref('');

function fillDemo(username, password) {
  form.username = username;
  form.password = password;
  errorText.value = '';
}

async function submit() {
  if (loading.value) return;
  errorText.value = '';
  if (!form.username.trim() || !form.password) {
    errorText.value = '请输入用户名和密码';
    return;
  }
  loading.value = true;
  try {
    const user = await auth.login({ username: form.username.trim(), password: form.password });
    toast.success(`欢迎回来，${user.nickname}`);
    const redirect = typeof route.query.redirect === 'string' && route.query.redirect.startsWith('/')
      ? route.query.redirect
      : '/';
    router.replace(redirect);
  } catch (error) {
    errorText.value = error.message;
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <AuthShell
    eyebrow="Welcome back"
    title="欢迎回来，同学"
    subtitle="登录后可以收藏、发布闲置、发起预订，还能和卖家私信沟通。"
  >
    <form class="space-y-4" @submit.prevent="submit">
      <div
        v-if="errorText"
        class="rounded-2xl border border-coral/20 bg-coral/10 px-4 py-3 text-sm text-coral"
      >
        {{ errorText }}
      </div>

      <div>
        <label class="label-base" for="login-username">用户名</label>
        <input
          id="login-username"
          v-model="form.username"
          type="text"
          autocomplete="username"
          class="input-base"
          placeholder="请输入用户名"
        />
      </div>

      <div>
        <label class="label-base" for="login-password">密码</label>
        <input
          id="login-password"
          v-model="form.password"
          type="password"
          autocomplete="current-password"
          class="input-base"
          placeholder="请输入密码"
        />
      </div>

      <button type="submit" class="btn-primary w-full !py-3" :disabled="loading">
        {{ loading ? '登录中…' : '登录' }}
      </button>
    </form>

    <div class="mt-6 rounded-2xl border border-jade/10 bg-jade/5 p-4">
      <p class="text-xs font-semibold text-ink">演示账号（可直接体验）</p>
      <div class="mt-3 flex flex-wrap gap-2">
        <button type="button" class="btn-secondary !px-3 !py-1.5 text-xs" @click="fillDemo('wangcan', '12345678')">
          填写买家账号 wangcan
        </button>
        <button type="button" class="btn-secondary !px-3 !py-1.5 text-xs" @click="fillDemo('admin', 'admin123')">
          填写管理员 admin
        </button>
      </div>
      <p class="mt-2.5 text-[11px] leading-relaxed text-ink/45">
        普通同学演示账号密码均为 12345678；管理员账号用于查看运营看板。
      </p>
    </div>

    <p class="mt-6 text-center text-sm text-ink-soft">
      还没有账号？
      <RouterLink to="/register" class="font-semibold text-jade hover:underline">注册一个，加入青鲤集</RouterLink>
    </p>
  </AuthShell>
</template>
