import { Check } from "lucide-react";

import { ACCENTS } from "./designOptions";

/** Compact accent swatches used in the export dialog footer. */
export default function AccentSelector({ value, onChange }) {
  const selected = ACCENTS.find((accent) => accent.id === value) || ACCENTS[0];

  return (
    <div className="flex items-center gap-2.5">
      <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
        Accent
      </span>
      <div className="flex items-center gap-1.5" role="group" aria-label="Accent colour">
        {ACCENTS.map((accent) => {
          const active = accent.id === value;
          return (
            <button
              key={accent.id}
              type="button"
              aria-pressed={active}
              aria-label={accent.label}
              title={accent.label}
              onClick={() => onChange(accent.id)}
              className={`grid h-6 w-6 place-items-center rounded-full ring-offset-2 ring-offset-card transition ${
                active ? "ring-2 ring-primary" : "ring-1 ring-border hover:scale-105"
              }`}
              style={{ backgroundColor: accent.hex }}
            >
              {active && <Check size={11} className="text-white" />}
            </button>
          );
        })}
      </div>
      <span className="w-12 text-[11px] font-semibold text-muted-foreground">
        {selected.label}
      </span>
    </div>
  );
}
