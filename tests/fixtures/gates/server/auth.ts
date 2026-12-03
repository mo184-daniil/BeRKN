import GoogleProvider from "next-auth/providers/google";
import YandexProvider from "next-auth/providers/yandex";

// На российском домене — только российские способы входа.
export function providersFor(host: string) {
  const list = [YandexProvider({ clientId: process.env.YANDEX_ID! })];
  if (!host.endsWith(".ru")) {
    list.push(GoogleProvider({ clientId: process.env.GOOGLE_ID! }));
  }
  return list;
}
