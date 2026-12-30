<script setup>
import BrandMark from './BrandMark.vue';

defineProps({
  eyebrow: { type: String, default: '欢迎来到青鲤集' },
  title: { type: String, default: '' },
  subtitle: { type: String, default: '' },
});
</script>

<template>
  <div class="container-page py-8 sm:py-12">
    <div class="grid items-stretch gap-6 lg:grid-cols-[1.05fr_0.95fr]">
      <aside class="relative hidden overflow-hidden rounded-[2.5rem] bg-jade-dark p-10 text-cream lg:flex lg:flex-col">
        <div class="absolute -right-16 -top-16 h-64 w-64 rounded-full bg-jade/40"></div>
        <div class="absolute -bottom-20 -left-12 h-56 w-56 rounded-full bg-amber/20"></div>
        <div class="relative flex items-center gap-3">
          <span class="grid h-12 w-12 place-items-center rounded-2xl bg-cream">
            <BrandMark :size="38" />
          </span>
          <div>
            <p class="font-display text-2xl font-bold">青鲤集</p>
            <p class="text-[10px] uppercase tracking-[0.25em] text-cream/50">Qingli Market</p>
          </div>
        </div>

        <div class="relative mt-20">
          <p class="text-sm font-medium text-amber">在校园里，让好东西游起来</p>
          <h2 class="mt-4 font-display text-4xl font-bold leading-tight">
            你的旧物，<br />可能是别人的<span class="text-amber">新故事</span>。
          </h2>
          <p class="mt-5 max-w-md text-sm leading-7 text-cream/65">
            一本划了重点的教材、一盏陪你熬夜的台灯、一辆载着你去上课的单车——它们都值得再被需要一次。
          </p>
        </div>

        <ul class="relative mt-10 space-y-3 text-sm text-cream/75">
          <li class="flex items-center gap-3">
            <span class="grid h-7 w-7 place-items-center rounded-full bg-cream/10 text-xs">01</span>
            实名注册，校内面交更安心
          </li>
          <li class="flex items-center gap-3">
            <span class="grid h-7 w-7 place-items-center rounded-full bg-cream/10 text-xs">02</span>
            私信沟通，当面验货再成交
          </li>
          <li class="flex items-center gap-3">
            <span class="grid h-7 w-7 place-items-center rounded-full bg-cream/10 text-xs">03</span>
            全程零手续费，闲置自由流转
          </li>
        </ul>

        <p class="relative mt-auto pt-10 text-xs text-cream/35">
          “鱼游过的地方，都会留下一点水光。”
        </p>
      </aside>

      <section class="card-base flex flex-col justify-center bg-paper/90 p-6 sm:p-10">
        <div class="mb-6 flex items-center gap-2 lg:hidden">
          <BrandMark :size="36" />
          <span class="font-display text-lg font-bold">青鲤集</span>
        </div>
        <p class="section-eyebrow">{{ eyebrow }}</p>
        <h1 class="mt-2 font-display text-3xl font-bold text-ink sm:text-4xl">{{ title }}</h1>
        <p v-if="subtitle" class="mt-3 text-sm leading-relaxed text-ink-soft">{{ subtitle }}</p>
        <div class="mt-7">
          <slot />
        </div>
      </section>
    </div>
  </div>
</template>
