import { Check } from "lucide-react";

import { usePreviewHtml } from "../../hooks/usePreviewHtml";
import ResumePage from "./ResumePage";
import { DENSITIES } from "./designOptions";

function DensityThumb({ template, density, accent }) {
  const { html, failed } = usePreviewHtml({ template, density, accent });

  if (!html || failed) {
    return <div className="h-20 animate-pulse bg-surface" />;
  }

  return (
    <ResumePage
      html={html}
      title={`${density} density preview`}
      frameHeight={80}
      className="pointer-events-none"
    />
  );
}

export default function DensitySelector({ value, template, accent, onChange }) {
  return (
    <div>
      <p className="mb-2 text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
        Density
      </p>

      <div className="grid gap-2 sm:grid-cols-3">
        {DENSITIES.map((density) => {
          const selected = value === density.id;
          return (
            <button
              key={density.id}
              type="button"
              aria-pressed={selected}
              onClick={() => onChange(density.id)}
              className={`rounded-2xl border p-2.5 text-left transition ${
                selected
                  ? "border-primary bg-primary/5 ring-2 ring-primary/10"
                  : "border-border hover:bg-surface"
              }`}
            >
              <div className="relative block overflow-hidden rounded-lg border border-border bg-white">
                <DensityThumb template={template} density={density.id} accent={accent} />
                {selected && (
                  <span className="absolute right-1 top-1 grid h-4 w-4 place-items-center rounded-full bg-primary text-primary-foreground">
                    <Check size={9} />
                  </span>
                )}
              </div>
              <span className="mt-2 block text-xs font-bold">{density.label}</span>
              <span className="mt-0.5 block text-[10px] text-muted-foreground">
                {density.hint}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
