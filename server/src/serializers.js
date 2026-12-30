export function toUser(row) {
  if (!row) return null;
  return {
    id: row.id,
    username: row.username,
    nickname: row.nickname,
    campus: row.campus,
    contact: row.contact,
    role: row.role,
    avatarColor: row.avatar_color,
    createdAt: row.created_at,
  };
}

export function toItem(row) {
  if (!row) return null;
  return {
    id: row.id,
    sellerId: row.seller_id,
    title: row.title,
    description: row.description,
    price: row.price,
    originalPrice: row.original_price,
    category: row.category,
    condition: row.condition,
    campus: row.campus,
    image: row.image,
    status: row.status,
    views: row.views,
    createdAt: row.created_at,
    updatedAt: row.updated_at,
    sellerNickname: row.seller_nickname,
    sellerColor: row.seller_color,
    sellerCampus: row.seller_campus,
    sellerContact: row.seller_contact || '',
    favCount: row.fav_count ?? 0,
    activeOrderCount: row.active_order_count ?? 0,
  };
}

export function toOrder(row, userId) {
  if (!row) return null;
  return {
    id: row.id,
    itemId: row.item_id,
    buyerId: row.buyer_id,
    sellerId: row.seller_id,
    status: row.status,
    message: row.message,
    reply: row.reply,
    createdAt: row.created_at,
    updatedAt: row.updated_at,
    role: row.buyer_id === userId ? 'buyer' : 'seller',
    buyerNickname: row.buyer_nickname,
    buyerColor: row.buyer_color,
    sellerNickname: row.seller_nickname,
    sellerColor: row.seller_color,
    item: {
      id: row.item_id,
      title: row.item_title,
      category: row.item_category,
      image: row.item_image,
      price: row.item_price,
      status: row.item_status,
    },
  };
}

export function toMessage(row) {
  if (!row) return null;
  return {
    id: row.id,
    itemId: row.item_id,
    senderId: row.sender_id,
    receiverId: row.receiver_id,
    content: row.content,
    readAt: row.read_at,
    createdAt: row.created_at,
  };
}
