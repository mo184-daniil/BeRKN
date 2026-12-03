const INVOICE_URL = "https://api.nowpayments.io/v1/invoice";

export async function cryptoInvoice(amount: number) {
  const res = await fetch(INVOICE_URL, { method: "POST", body: JSON.stringify({ price_amount: amount }) });
  return res.json();
}
