import { ref } from 'vue';

export const toasts = ref([]);
let sequence = 0;

export function removeToast(id) {
  toasts.value = toasts.value.filter((item) => item.id !== id);
}

export function pushToast(message, type = 'info', duration = 3200) {
  const id = ++sequence;
  toasts.value = [...toasts.value, { id, message, type }];
  window.setTimeout(() => removeToast(id), duration);
  return id;
}

export function useToast() {
  return {
    toasts,
    removeToast,
    success: (message) => pushToast(message, 'success'),
    error: (message) => pushToast(message, 'error', 4200),
    info: (message) => pushToast(message, 'info'),
  };
}
