import { useEffect, useMemo, useState } from "react";
import { fetchDefaultSeller, fetchTemplates, generate } from "./api";
import { PartyForm } from "./components/PartyForm";
import { ItemsEditor, emptyItem } from "./components/ItemsEditor";
import { Field } from "./components/Field";
import { money, subtotal, vatAmount } from "./format";
import { emptyParty } from "./types";
import type { GenerateResponse, LineItem, Party, TemplateInfo } from "./types";

function docBadge(docType: string): string {
  return { contract: "ДГ", invoice: "СЧ", act: "АКТ" }[docType] ?? "DOC";
}

export function App() {
  const [templates, setTemplates] = useState<TemplateInfo[]>([]);
  const [selected, setSelected] = useState<string[]>([]);
  const [seller, setSeller] = useState<Party>(emptyParty());
  const [buyer, setBuyer] = useState<Party>(emptyParty());
  const [subject, setSubject] = useState("");
  const [number, setNumber] = useState("");
  const [items, setItems] = useState<LineItem[]>([emptyItem()]);

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<GenerateResponse | null>(null);

  useEffect(() => {
    fetchTemplates()
      .then((list) => {
        setTemplates(list);
        setSelected(list.map((t) => t.id)); // по умолчанию отмечаем весь пакет
      })
      .catch((e) => setError(String(e.message ?? e)));
    fetchDefaultSeller()
      .then(setSeller)
      .catch(() => {/* реквизиты можно ввести вручную */});
  }, []);

  const sub = useMemo(() => subtotal(items), [items]);
  const vat = useMemo(() => vatAmount(sub), [sub]);

  const toggleDoc = (id: string) =>
    setSelected((cur) =>
      cur.includes(id) ? cur.filter((x) => x !== id) : [...cur, id]
    );

  const canSubmit =
    !busy &&
    selected.length > 0 &&
    buyer.name.trim() !== "" &&
    items.some((it) => it.name.trim() !== "");

  async function onGenerate() {
    setBusy(true);
    setError(null);
    setResult(null);
    try {
      const response = await generate({
        documents: selected,
        buyer,
        seller,
        deal: {
          number,
          date: null,
          subject,
          payment_days: 5,
          items: items.filter((it) => it.name.trim() !== ""),
        },
      });
      setResult(response);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="shell">
      <header className="masthead">
        <div>
          <h1 className="brand">
            Бланк<span>.</span>
          </h1>
        </div>
        <p>Заполните данные один раз — получите готовый пакет договоров, счетов и актов в Word.</p>
      </header>

      <div className="layout">
        <div>
          <section className="section">
            <h2>Продавец (исполнитель)</h2>
            <p className="hint">Предзаполнено реквизитами по умолчанию — можно оставить как есть.</p>
            <PartyForm party={seller} onChange={setSeller} withBank />
          </section>

          <section className="section">
            <h2>Покупатель (заказчик)</h2>
            <PartyForm party={buyer} onChange={setBuyer} />
          </section>

          <section className="section">
            <h2>Сделка</h2>
            <div className="grid cols-2" style={{ marginBottom: 14 }}>
              <Field label="Номер документа" value={number} onChange={setNumber}
                placeholder="если пусто — подставится автоматически" />
              <Field label="Предмет / назначение" value={subject} onChange={setSubject}
                placeholder="разработка сайта" />
            </div>
            <ItemsEditor items={items} onChange={setItems} />
          </section>

          <section className="section">
            <h2>Какие документы сгенерировать</h2>
            <div className="docs">
              {templates.map((t) => {
                const on = selected.includes(t.id);
                return (
                  <label key={t.id} className={on ? "doc-check on" : "doc-check"}>
                    <input type="checkbox" checked={on} onChange={() => toggleDoc(t.id)} />
                    <span>
                      <span className="t">{t.title}</span>
                      <span className="d">{t.description}</span>
                    </span>
                  </label>
                );
              })}
              {templates.length === 0 && <div className="empty">Загрузка шаблонов…</div>}
            </div>
          </section>
        </div>

        <aside className="aside">
          <section className="section">
            <h2>Итого</h2>
            <div className="totals-row">
              <span>Позиций</span>
              <span className="num">{items.filter((i) => i.name.trim()).length}</span>
            </div>
            <div className="totals-row">
              <span>В том числе НДС 20%</span>
              <span className="num">{money(vat)} ₽</span>
            </div>
            <div className="totals-row grand">
              <span>Всего</span>
              <span className="num">{money(sub)} ₽</span>
            </div>
            <div style={{ marginTop: 18 }}>
              <button className="btn-primary" onClick={onGenerate} disabled={!canSubmit}>
                {busy ? "Генерирую…" : "Сгенерировать документы"}
              </button>
            </div>
            {error && <div className="error">{error}</div>}
          </section>

          {result && (
            <section className="section">
              <h2>Готовые документы</h2>
              <div className="words" style={{ marginTop: 0, marginBottom: 14 }}>
                {result.total_in_words}
              </div>
              {result.documents.map((doc) => (
                <div className="result-file" key={doc.filename}>
                  <div className="ic">{docBadge(doc.doc_type)}</div>
                  <div className="meta">
                    <div className="n">{doc.filename}</div>
                    <div className="s">{(doc.size / 1024).toFixed(0)} КБ · Word</div>
                  </div>
                  <a className="dl" href={doc.download_url}>
                    Скачать
                  </a>
                </div>
              ))}
              <a className="zip-all" href={result.zip_url}>
                Скачать всё одним архивом (.zip)
              </a>
            </section>
          )}
        </aside>
      </div>
    </div>
  );
}
