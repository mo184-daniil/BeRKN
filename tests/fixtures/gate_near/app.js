const isRuDomain = window.location.hostname.endsWith(".ru");

function formatPrice(value) {
  return new Intl.NumberFormat("ru-RU").format(value);
}

function renderPrices(list) {
  return list.map(formatPrice).join(", ");
}

function renderFooter() {
  return "© 2026";
}

export function renderHeader() {
  const local = window.__LOCAL__;
  if (local) {
    return "<a href='/auth/vk'>VK ID</a>";
  }
  return "<a href='https://accounts.google.com/o/oauth2/v2/auth?client_id=demo'>Google</a>";
}
