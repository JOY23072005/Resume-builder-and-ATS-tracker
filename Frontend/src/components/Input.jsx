import { useId } from "react";

export default function Input({
  type = "text",
  placeholder,
  value,
  onChange,
  label,
  name,
  autoComplete,
  required = false,
  className = "",
  ...rest
}) {
  const id = useId();

  return (
    <label htmlFor={id} className="block">
      {label && (
        <span className="mb-1.5 block text-[11px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
          {label}
        </span>
      )}
      <input
        id={id}
        type={type}
        name={name}
        placeholder={placeholder}
        value={value}
        onChange={onChange}
        autoComplete={autoComplete}
        required={required}
        aria-label={label || placeholder}
        className={`w-full rounded-2xl border border-border bg-surface/50 px-4 py-3.5 text-sm text-foreground outline-none transition placeholder:text-muted-foreground/70 focus:border-primary/50 focus:bg-card focus:ring-4 focus:ring-primary/10 ${className}`}
        {...rest}
      />
    </label>
  );
}
