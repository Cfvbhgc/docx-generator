import type { LineItem } from "./types";

const VAT_RATE = 20; // НДС «в том числе», как считает бэкенд по умолчанию.

function toNumber(value: string): number {
  const n = Number.parseFloat(value.replace(",", ".").replace(/\s/g, ""));
  return Number.isFinite(n) ? n : 0;
}

export function itemAmount(item: LineItem): number {
  return toNumber(item.quantity) * toNumber(item.price);
}

export function subtotal(items: LineItem[]): number {
  return items.reduce((sum, item) => sum + itemAmount(item), 0);
}

/** НДС извлекается ИЗ суммы, а не начисляется сверху — как в бэкенде. */
export function vatAmount(total: number): number {
  return (total * VAT_RATE) / (100 + VAT_RATE);
}

export function money(value: number): string {
  return value
    .toLocaleString("ru-RU", { minimumFractionDigits: 2, maximumFractionDigits: 2 })
    .replace(/ /g, " ");
}
