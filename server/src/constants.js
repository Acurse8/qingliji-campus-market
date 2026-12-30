export const CATEGORIES = [
  { key: 'books', name: '教材书籍', emoji: '📚' },
  { key: 'digital', name: '数码电子', emoji: '💻' },
  { key: 'sports', name: '运动出行', emoji: '🚲' },
  { key: 'daily', name: '生活日用', emoji: '🪴' },
  { key: 'clothing', name: '服饰箱包', emoji: '🧥' },
  { key: 'hobby', name: '兴趣乐器', emoji: '🎸' },
  { key: 'other', name: '其他闲置', emoji: '📦' },
];

export const CATEGORY_KEYS = CATEGORIES.map((c) => c.key);

export const CONDITIONS = [
  { key: 'brand_new', name: '全新未拆' },
  { key: 'like_new', name: '几乎全新' },
  { key: 'good', name: '成色良好' },
  { key: 'fair', name: '正常使用' },
];

export const CONDITION_KEYS = CONDITIONS.map((c) => c.key);

export const CAMPUSES = ['呈贡校区', '东陆校区', '其他校区'];

export const ITEM_STATUSES = ['on_sale', 'reserved', 'sold', 'off_shelf'];

export const ORDER_STATUSES = ['pending', 'accepted', 'rejected', 'completed', 'cancelled'];

export function categoryName(key) {
  return CATEGORIES.find((c) => c.key === key)?.name || '其他闲置';
}
