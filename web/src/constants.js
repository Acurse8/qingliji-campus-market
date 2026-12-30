export const CATEGORIES = [
  {
    key: 'books',
    name: '教材书籍',
    emoji: '📚',
    blurb: '课本、考研、课外书',
    bg: 'linear-gradient(135deg, #f3d9a4 0%, #fbf0dc 55%, #f5e7cf 100%)',
  },
  {
    key: 'digital',
    name: '数码电子',
    emoji: '💻',
    blurb: '平板、耳机、配件',
    bg: 'linear-gradient(135deg, #c7d9e8 0%, #e8f1f7 55%, #dceaf3 100%)',
  },
  {
    key: 'sports',
    name: '运动出行',
    emoji: '🚲',
    blurb: '单车、球拍、运动装备',
    bg: 'linear-gradient(135deg, #bfd8c4 0%, #e7f0e4 55%, #d8e8d6 100%)',
  },
  {
    key: 'daily',
    name: '生活日用',
    emoji: '🪴',
    blurb: '台灯、收纳、绿植',
    bg: 'linear-gradient(135deg, #efd0c2 0%, #f8e9e1 55%, #f1ddd3 100%)',
  },
  {
    key: 'clothing',
    name: '服饰箱包',
    emoji: '🧥',
    blurb: '外套、帆布包、鞋子',
    bg: 'linear-gradient(135deg, #d9cfe6 0%, #f0eaf7 55%, #e3daee 100%)',
  },
  {
    key: 'hobby',
    name: '兴趣乐器',
    emoji: '🎸',
    blurb: '吉他、数位板、手作',
    bg: 'linear-gradient(135deg, #f0cdb0 0%, #f9eadb 55%, #f3dcc8 100%)',
  },
  {
    key: 'other',
    name: '其他闲置',
    emoji: '📦',
    blurb: '意想不到的宝贝',
    bg: 'linear-gradient(135deg, #d5d0c2 0%, #efebe0 55%, #e4dfd2 100%)',
  },
];

export const CATEGORY_MAP = Object.fromEntries(CATEGORIES.map((c) => [c.key, c]));

export const CONDITIONS = [
  { key: 'brand_new', name: '全新未拆', short: '全新' },
  { key: 'like_new', name: '几乎全新', short: '几乎全新' },
  { key: 'good', name: '成色良好', short: '成色良好' },
  { key: 'fair', name: '正常使用', short: '正常使用' },
];

export const CONDITION_MAP = Object.fromEntries(CONDITIONS.map((c) => [c.key, c]));

export const CAMPUSES = ['呈贡校区', '东陆校区', '其他校区'];

export const ITEM_STATUS = {
  on_sale: { label: '在售', class: 'bg-emerald-100 text-emerald-700', dot: 'bg-emerald-500' },
  reserved: { label: '已预订', class: 'bg-amber-100 text-amber-700', dot: 'bg-amber-500' },
  sold: { label: '已售出', class: 'bg-stone-200 text-stone-600', dot: 'bg-stone-400' },
  off_shelf: { label: '已下架', class: 'bg-stone-200 text-stone-600', dot: 'bg-stone-400' },
};

export const ORDER_STATUS = {
  pending: { label: '待卖家确认', class: 'bg-amber-100 text-amber-700' },
  accepted: { label: '已接受 · 待成交', class: 'bg-sky-100 text-sky-700' },
  rejected: { label: '已拒绝', class: 'bg-stone-200 text-stone-600' },
  completed: { label: '已完成', class: 'bg-emerald-100 text-emerald-700' },
  cancelled: { label: '已取消', class: 'bg-stone-200 text-stone-600' },
};

export const SORT_OPTIONS = [
  { key: 'latest', name: '最新发布' },
  { key: 'hot', name: '最多浏览' },
  { key: 'price_asc', name: '价格从低到高' },
  { key: 'price_desc', name: '价格从高到低' },
];
