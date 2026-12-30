<script setup>
defineProps({
  size: { type: Number, default: 44 },
});
</script>

<template>
  <svg :width="size" :height="size" viewBox="0 0 64 64" role="img" aria-label="青鲤集">
    <rect width="64" height="64" rx="18" fill="#143c32" />
    <circle cx="32" cy="32" r="27" fill="none" stroke="rgba(248,244,234,0.12)" stroke-width="1.5" />
    <path
      d="M12 33c7-11 23-15 35-9 5 2.5 8.5 6 11 9-2.5 3-6 6.5-11 9-12 6-28 2-35-9z"
      fill="#f8f4ea"
    />
    <path d="M57 33c2-6 4-10 7-13-1 9-1 17 0 26-3-3-5-7-7-13z" fill="#f8f4ea" />
    <circle cx="24" cy="30" r="2.6" fill="#143c32" />
    <circle cx="25" cy="29" r="0.9" fill="#fff" />
    <path
      d="M31 26c-3 3-3 10 0 14"
      stroke="#143c32"
      stroke-opacity=".25"
      stroke-width="1.8"
      fill="none"
      stroke-linecap="round"
    />
    <path d="M34 41c3 5 7 7 11 7-2-4-5-7-8-9z" fill="#e7a33e" />
    <circle cx="13" cy="17" r="2.2" fill="rgba(248,244,234,0.45)" />
    <circle cx="19" cy="11" r="1.4" fill="rgba(248,244,234,0.35)" />
  </svg>
</template>
