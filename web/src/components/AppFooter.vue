<script setup>
import BrandMark from './BrandMark.vue';
</script>

<template>
  <footer class="mt-20 bg-jade-dark text-cream">
    <div class="container-page grid gap-10 py-14 md:grid-cols-[1.3fr_1fr_1fr_1fr]">
      <div>
        <div class="flex items-center gap-3">
          <span class="grid h-11 w-11 place-items-center rounded-2xl bg-cream">
            <BrandMark :size="36" />
          </span>
          <div>
            <p class="font-display text-xl font-bold">青鲤集</p>
            <p class="text-[10px] uppercase tracking-[0.24em] text-cream/50">Qingli Market</p>
          </div>
        </div>
        <p class="mt-4 max-w-xs text-sm leading-relaxed text-cream/65">
          让闲置物品在校园里继续流转。少一点浪费，多一点相遇，每件旧物都值得下一位主人。
        </p>
      </div>

      <div>
        <p class="text-xs font-semibold uppercase tracking-[0.2em] text-cream/40">逛一逛</p>
        <div class="mt-4 flex flex-col gap-2.5 text-sm text-cream/70">
          <RouterLink to="/market" class="transition hover:text-cream">全部闲置</RouterLink>
          <RouterLink
            :to="{ name: 'market', query: { category: 'books' } }"
            class="transition hover:text-cream"
          >
            教材书籍
          </RouterLink>
          <RouterLink
            :to="{ name: 'market', query: { category: 'digital' } }"
            class="transition hover:text-cream"
          >
            数码电子
          </RouterLink>
          <RouterLink
            :to="{ name: 'market', query: { category: 'sports' } }"
            class="transition hover:text-cream"
          >
            运动出行
          </RouterLink>
        </div>
      </div>

      <div>
        <p class="text-xs font-semibold uppercase tracking-[0.2em] text-cream/40">开始使用</p>
        <div class="mt-4 flex flex-col gap-2.5 text-sm text-cream/70">
          <RouterLink to="/register" class="transition hover:text-cream">注册账号</RouterLink>
          <RouterLink to="/publish" class="transition hover:text-cream">发布一件闲置</RouterLink>
          <RouterLink :to="{ name: 'account', query: { tab: 'messages' } }" class="transition hover:text-cream">
            私信消息
          </RouterLink>
          <RouterLink :to="{ name: 'account', query: { tab: 'bought' } }" class="transition hover:text-cream">
            我买到的
          </RouterLink>
        </div>
      </div>

      <div>
        <p class="text-xs font-semibold uppercase tracking-[0.2em] text-cream/40">交易小贴士</p>
        <ul class="mt-4 space-y-2.5 text-sm leading-relaxed text-cream/65">
          <li>· 优先选择校内公共区域当面交易</li>
          <li>· 当面验货后再确认收款</li>
          <li>· 不点击陌生链接、不提前转账</li>
          <li>· 遇到问题及时联系管理员</li>
        </ul>
      </div>
    </div>

    <div class="border-t border-cream/10">
      <div class="container-page flex flex-col items-center justify-between gap-2 py-5 text-xs text-cream/40 sm:flex-row">
        <p>© 2026 青鲤集 · 云南大学校园闲置交易平台</p>
        <p>Web 技术及应用开发 · 期末大作业 · 王灿 20241120156</p>
      </div>
    </div>
  </footer>
</template>
