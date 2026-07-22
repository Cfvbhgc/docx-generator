import type { Party } from "../types";
import { Field } from "./Field";

interface PartyFormProps {
  party: Party;
  onChange: (party: Party) => void;
  /** У продавца показываем банковские реквизиты, у покупателя — нет. */
  withBank?: boolean;
}

export function PartyForm({ party, onChange, withBank }: PartyFormProps) {
  const set = (key: keyof Party) => (value: string) =>
    onChange({ ...party, [key]: value });

  return (
    <>
      <div className="grid cols-2">
        <Field label="Наименование" value={party.name} onChange={set("name")} wide
          placeholder="ООО «Ромашка»" />
        <Field label="ИНН" value={party.inn} onChange={set("inn")} />
        <Field label="КПП" value={party.kpp} onChange={set("kpp")} />
        <Field label="ОГРН / ОГРНИП" value={party.ogrn} onChange={set("ogrn")} />
        <Field label="Телефон" value={party.phone} onChange={set("phone")} />
        <Field label="Юридический адрес" value={party.address} onChange={set("address")} wide />
        <Field label="Подписант (ФИО)" value={party.signatory} onChange={set("signatory")} />
        <Field label="Должность" value={party.signatory_title} onChange={set("signatory_title")} />
      </div>

      {withBank && (
        <div className="grid cols-2" style={{ marginTop: 14 }}>
          <Field label="Банк" value={party.bank_name} onChange={set("bank_name")} wide />
          <Field label="БИК" value={party.bank_bik} onChange={set("bank_bik")} />
          <Field label="Корр. счёт" value={party.corr_account} onChange={set("corr_account")} />
          <Field label="Расчётный счёт" value={party.bank_account} onChange={set("bank_account")} wide />
        </div>
      )}
    </>
  );
}
