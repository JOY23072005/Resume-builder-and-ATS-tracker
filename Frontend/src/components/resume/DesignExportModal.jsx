import { useEffect, useState } from "react";
import { Download, Loader2, X } from "lucide-react";

import { usePreviewHtml } from "../../hooks/usePreviewHtml";
import AccentSelector from "./AccentSelector";
import DensitySelector from "./DensitySelector";
import ResumePage from "./ResumePage";
import TemplateSelector from "./TemplateSelector";
import { DEFAULT_ACCENT, DEFAULT_DENSITY, DEFAULT_TEMPLATE } from "./designOptions";

export default function DesignExportModal({ onClose, resumeData, onExport }) {
  const [draft, setDraft] = useState(() => ({
    template: resumeData?.template || DEFAULT_TEMPLATE,
    density: resumeData?.density || DEFAULT_DENSITY,
    accent: resumeData?.accent || DEFAULT_ACCENT,
  }));
  const [exporting, setExporting] = useState(false);
  const [error, setError] = useState("");

  const { html, failed } = usePreviewHtml({
    template: draft.template,
    density: draft.density,
    accent: draft.accent,
  });

  useEffect(() => {
    const onKeyDown = (event) => {
      if (event.key === "Escape") onClose?.();
    };

    const previousOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    document.addEventListener("keydown", onKeyDown);

    return () => {
      document.removeEventListener("keydown", onKeyDown);
      document.body.style.overflow = previousOverflow;
    };
  }, [onClose]);

  const handleExport = async () => {
    setExporting(true);
    setError("");
    try {
      const exported = await onExport?.(draft);
      if (exported) onClose?.();
      else setError("Export did not finish. Your design is kept, so try again.");
    } finally {
      setExporting(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-[90] flex items-start justify-center overflow-y-auto bg-ink/45 p-4 backdrop-blur-sm sm:p-6"
      onMouseDown={(event) => {
        if (event.target === event.currentTarget && !exporting) onClose?.();
      }}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="design-export-title"
        className="relative my-auto w-full max-w-5xl rounded-3xl border border-border bg-card shadow-lift"
      >
        <div className="flex items-start justify-between gap-4 border-b border-border px-5 py-4">
          <div className="min-w-0">
            <h2 id="design-export-title" className="text-sm font-extrabold">
              Preview &amp; export
            </h2>
            <p className="mt-0.5 text-[11px] text-muted-foreground">
              Choose a template, density and accent on a sample resume, then
              export your own resume in exactly that design.
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            disabled={exporting}
            autoFocus
            className="grid h-8 w-8 shrink-0 place-items-center rounded-full border border-border bg-card text-muted-foreground transition hover:text-foreground disabled:opacity-50"
            aria-label="Close preview"
          >
            <X size={15} />
          </button>
        </div>

        <div className="grid gap-5 p-4 sm:p-5 lg:grid-cols-[300px_minmax(0,1fr)]">
          <div className="space-y-5 lg:max-h-[62vh] lg:overflow-y-auto lg:pr-1">
            <TemplateSelector
              value={draft.template}
              density={draft.density}
              accent={draft.accent}
              onChange={(template) => setDraft((current) => ({ ...current, template }))}
            />
            <DensitySelector
              value={draft.density}
              template={draft.template}
              accent={draft.accent}
              onChange={(density) => setDraft((current) => ({ ...current, density }))}
            />
          </div>

          <div className="min-w-0">
            <div className="mb-2 flex items-center justify-between gap-2 px-1">
              <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-muted-foreground">
                Sample resume
              </span>
              <span className="text-[10px] text-muted-foreground">A4 · matches your PDF</span>
            </div>
            <div className="max-h-[62vh] overflow-auto rounded-2xl border border-border bg-surface/60 p-3">
              {failed ? (
                <p className="p-6 text-xs text-muted-foreground">
                  Preview is unavailable right now. You can still export — the
                  PDF uses the design selected on the left.
                </p>
              ) : html ? (
                <ResumePage
                  html={html}
                  title={`${draft.template} ${draft.density} sample`}
                  className="rounded-xl border border-border shadow-soft"
                />
              ) : (
                <div className="flex aspect-[210/297] items-center justify-center gap-2 rounded-xl border border-border bg-white text-xs text-muted-foreground">
                  <Loader2 size={15} className="animate-spin" />
                  Rendering preview…
                </div>
              )}
            </div>
          </div>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-border px-5 py-3">
          <AccentSelector
            value={draft.accent}
            onChange={(accent) => setDraft((current) => ({ ...current, accent }))}
          />
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={onClose}
              disabled={exporting}
              className="rounded-full border border-border bg-card px-4 py-2.5 text-xs font-bold transition hover:border-primary/40 disabled:opacity-50"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={handleExport}
              disabled={exporting}
              className="inline-flex items-center gap-2 rounded-full bg-primary px-4 py-2.5 text-xs font-bold text-primary-foreground shadow-sm shadow-primary/20 transition hover:bg-primary/90 disabled:opacity-60"
            >
              {exporting ? (
                <Loader2 size={13} className="animate-spin" />
              ) : (
                <Download size={13} />
              )}
              Save &amp; export PDF
            </button>
          </div>
        </div>

        {error && (
          <p className="px-5 pb-4 text-[11px] font-semibold text-red-500">{error}</p>
        )}
      </div>
    </div>
  );
}
