<script setup>
import { reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import AuthShell from '../components/AuthShell.vue';
import { CAMPUSES } from '../constants.js';
import { useAuthStore } from '../stores/auth.js';
import { useToast } from '../composables/toast.js';

const auth = useAuthStore();
const router = useRouter();
const toast = useToast();

const form = reactive({
  username: '',
  nickname: '',
  campus: '呈贡校区',
  contact: '',
  password: '',
  confirmPassword: '',
});

const loading = ref(false);
const errorText = ref('');

async function submit() {
  if (loading.value) return;
  errorText.value = '';

  const username = form.username.trim();
  const nickname = form.nickname.trim();
  if (!/^[a-zA-Z0-9_]{3,20}$/.test(username)) {
    errorText.value = '用户名需为 3—20 位字母、数字或下划线';
    return;
  }
  if (nickname.length < 2 || nickname.length > 16) {
    errorText.value = '昵称需为 2—16 个字符';
    return;
  }
  if (form.password.length < 6 || form.password.length > 32) {
    errorText.value = '密码需为 6—32 位';
    return;
  }
  if (form.password !== form.confirmPassword) {
    errorText.value = '两次输入的密码不一致';
    return;
  }

  loading.value = true;
  try {
    const user = await auth.register({
      username,
      nickname,
      campus: form.campus,
      contact: form.contact.trim(),
      password: form.password,
    });
    toast.success(`注册成功，欢迎你，${user.nickname}`);
    router.replace('/');
  } catch (error) {
    errorText.value = error.message;
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <AuthShell
    eyebrow="Join Qingli"
    title="加入青鲤集"
    subtitle="花一分钟注册，开始处理你的闲置，也把需要的好物带回去。"
  >
    <form class="space-y-4" @submit.prevent="submit">
      <div
        v-if="errorText"
        class="rounded-2xl border border-coral/20 bg-coral/10 px-4 py-3 text-sm text-coral"
      >
        {{ errorText }}
      </div>

      <div class="grid gap-4 sm:grid-cols-2">
        <div>
          <label class="label-base" for="reg-username">用户名</label>
          <input
            id="reg-username"
            v-model="form.username"
            type="text"
            autocomplete="username"
            class="input-base"
            placeholder="3—20 位字母或数字"
          />
        </div>
        <div>
          <label class="label-base" for="reg-nickname">昵称</label>
          <input
            id="reg-nickname"
            v-model="form.nickname"
            type="text"
            autocomplete="nickname"
            class="input-base"
            placeholder="同学们看到的名字"
          />
        </div>
      </div>

      <div class="grid gap-4 sm:grid-cols-2">
        <div>
          <label class="label-base" for="reg-campus">常驻校区</label>
          <select id="reg-campus" v-model="form.campus" class="input-base">
            <option v-for="campus in CAMPUSES" :key="campus" :value="campus">{{ campus }}</option>
          </select>
        </div>
        <div>
          <label class="label-base" for="reg-contact">联系方式（选填）</label>
          <input
            id="reg-contact"
            v-model="form.contact"
            type="text"
            class="input-base"
            maxlength="40"
            placeholder="微信号 / QQ / 手机号"
          />
        </div>
      </div>

      <div class="grid gap-4 sm:grid-cols-2">
        <div>
          <label class="label-base" for="reg-password">密码</label>
          <input
            id="reg-password"
            v-model="form.password"
            type="password"
            autocomplete="new-password"
            class="input-base"
            placeholder="至少 6 位"
          />
        </div>
        <div>
          <label class="label-base" for="reg-password2">确认密码</label>
          <input
            id="reg-password2"
            v-model="form.confirmPassword"
            type="password"
            autocomplete="new-password"
            class="input-base"
            placeholder="再输入一次"
          />
        </div>
      </div>

      <button type="submit" class="btn-primary w-full !py-3" :disabled="loading">
        {{ loading ? '注册中…' : '注册并进入青鲤集' }}
      </button>
    </form>

    <p class="mt-6 text-center text-sm text-ink-soft">
      已经有账号了？
      <RouterLink to="/login" class="font-semibold text-jade hover:underline">直接登录</RouterLink>
    </p>
  </AuthShell>
</template>
