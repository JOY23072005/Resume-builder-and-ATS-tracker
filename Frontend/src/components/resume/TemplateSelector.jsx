import { Check } from "lucide-react";

import { usePreviewHtml } from "../../hooks/usePreviewHtml";
import ResumePage from "./ResumePage";
import { TEMPLATES } from "./designOptions";

function TemplateThumb({ template, density, accent }) {
  const { html, failed } = usePreviewHtml({ template, density, accent });

  if (!html || failed) {
    return <div className="h-24 animate-pulse bg-surface" />;
  }

  return (
    <ResumePage
      html={html}
      title={`${template} template preview`}
      frameHeight={96}
      className="pointer-events-none"
    />
  );
}

export default function TemplateSelector({ value, density, accent, onChange }) {
  return (
    <div>
      <p className="mb-2 text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
        Template
      </p>

      <div className="grid gap-2 sm:grid-cols-2">
        {TEMPLATES.map((template) => {
          const selected = value === template.id;
          return (
            <button
              key={template.id}
              type="button"
              aria-pressed={selected}
              onClick={() => onChange(template.id)}
              className={`rounded-2xl border p-2.5 text-left transition ${
                selected
                  ? "border-primary bg-primary/5 ring-2 ring-primary/10"
                  : "border-border hover:bg-surface"
              }`}
            >
              <div className="relative block overflow-hidden rounded-xl border border-border bg-white">
                <TemplateThumb template={template.id} density={density} accent={accent} />
                {selected && (
                  <span className="absolute right-1.5 top-1.5 grid h-5 w-5 place-items-center rounded-full bg-primary text-primary-foreground">
                    <Check size={11} />
                  </span>
                )}
              </div>
              <span className="mt-2 block text-xs font-extrabold">{template.name}</span>
              <span className="mt-0.5 block text-[10px] text-muted-foreground">
                {template.description}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
