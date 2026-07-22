import type { LineItem } from "../types";
import { itemAmount, money } from "../format";

interface ItemsEditorProps {
  items: LineItem[];
  onChange: (items: LineItem[]) => void;
}

export function emptyItem(): LineItem {
  return { name: "", quantity: "1", unit: "шт.", price: "" };
}

export function ItemsEditor({ items, onChange }: ItemsEditorProps) {
  const update = (index: number, key: keyof LineItem, value: string) => {
    const next = items.slice();
    next[index] = { ...next[index], [key]: value };
    onChange(next);
  };
  const add = () => onChange([...items, emptyItem()]);
  const remove = (index: number) =>
    onChange(items.length > 1 ? items.filter((_, i) => i !== index) : items);

  return (
    <div className="items">
      <div className="item-row item-head">
        <div>Наименование</div>
        <div>Кол-во</div>
        <div>Ед.</div>
        <div>Цена</div>
        <div style={{ textAlign: "right" }}>Сумма</div>
        <div />
      </div>

      {items.map((item, i) => (
        <div className="item-row" key={i}>
          <input
            value={item.name}
            placeholder="Товар или услуга"
            onChange={(e) => update(i, "name", e.target.value)}
          />
          <input
            value={item.quantity}
            inputMode="decimal"
            onChange={(e) => update(i, "quantity", e.target.value)}
          />
          <input value={item.unit} onChange={(e) => update(i, "unit", e.target.value)} />
          <input
            value={item.price}
            inputMode="decimal"
            placeholder="0"
            onChange={(e) => update(i, "price", e.target.value)}
          />
          <div className="amount">{money(itemAmount(item))}</div>
          <button
            type="button"
            className="btn-remove"
            title="Удалить позицию"
            onClick={() => remove(i)}
          >
            ×
          </button>
        </div>
      ))}

      <button type="button" className="btn-ghost" onClick={add} style={{ alignSelf: "start" }}>
        + Добавить позицию
      </button>
    </div>
  );
}
