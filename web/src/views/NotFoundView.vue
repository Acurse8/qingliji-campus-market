<script setup>
import BrandMark from '../components/BrandMark.vue';
</script>

<template>
  <div class="container-page flex flex-col items-center justify-center py-24 text-center">
    <div class="relative">
      <p class="font-display text-[8rem] font-bold leading-none text-jade/10">404</p>
      <div class="absolute inset-0 grid place-items-center">
        <BrandMark :size="88" />
      </div>
    </div>
    <h1 class="mt-4 font-display text-3xl font-bold text-ink">这条鱼游到别的池塘去了</h1>
    <p class="mt-3 max-w-md text-sm leading-relaxed text-ink-soft">
      页面可能被主人收走了，或者链接拼错了一点点。别急，回到青鲤集重新出发吧。
    </p>
    <div class="mt-7 flex flex-wrap justify-center gap-3">
      <RouterLink to="/" class="btn-primary">回到首页</RouterLink>
      <RouterLink to="/market" class="btn-secondary">去闲置集市</RouterLink>
    </div>
  </div>
</template>
