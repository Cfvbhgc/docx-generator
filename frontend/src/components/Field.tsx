interface FieldProps {
  label: string;
  value: string;
  onChange: (value: string) => void;
  placeholder?: string;
  wide?: boolean;
  textarea?: boolean;
  type?: string;
}

export function Field({
  label,
  value,
  onChange,
  placeholder,
  wide,
  textarea,
  type = "text",
}: FieldProps) {
  return (
    <div className={wide ? "field wide" : "field"}>
      <label>{label}</label>
      {textarea ? (
        <textarea
          value={value}
          placeholder={placeholder}
          onChange={(e) => onChange(e.target.value)}
        />
      ) : (
        <input
          type={type}
          value={value}
          placeholder={placeholder}
          onChange={(e) => onChange(e.target.value)}
        />
      )}
    </div>
  );
}
