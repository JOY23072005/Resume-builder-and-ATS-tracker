import { Download, Save } from "lucide-react";

import TemplateSelector from "./TemplateSelector";

const DENSITIES = [
  { id: "compact", label: "Compact", hint: "Fits more on one page" },
  { id: "comfortable", label: "Comfortable", hint: "Balanced spacing" },
  { id: "spacious", label: "Spacious", hint: "Airy, editorial feel" },
];

export default function ResumeSettings({
  resumeData,
  setResumeData,
  onExport,
  onSave,
  saved,
}) {
  const updateSetting = (field, value) => {
    setResumeData({ ...resumeData, [field]: value });
  };

  return (
    <div className="mt-6 space-y-6 border-t border-border pt-6">
      <div>
        <h2 className="text-sm font-extrabold">Design & export</h2>
        <p className="mt-1 text-[11px] text-muted-foreground">
          Every template stays single-column and ATS-safe.
        </p>
      </div>

      <TemplateSelector resumeData={resumeData} setResumeData={setResumeData} />

      <div>
        <p className="mb-2 text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
          Density
        </p>
        <div className="grid gap-2 sm:grid-cols-3">
          {DENSITIES.map((density) => {
            const active = resumeData.density === density.id;
            return (
              <button
                key={density.id}
                type="button"
                onClick={() => updateSetting("density", density.id)}
                className={`rounded-2xl border p-3 text-left transition ${
                  active
                    ? "border-primary bg-primary/5 ring-2 ring-primary/10"
                    : "border-border hover:bg-surface"
                }`}
              >
                <span className="block text-xs font-bold">{density.label}</span>
                <span className="mt-0.5 block text-[10px] text-muted-foreground">
                  {density.hint}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={onSave}
          className="inline-flex items-center gap-2 rounded-full border border-border bg-card px-4 py-2.5 text-xs font-bold transition hover:border-primary/40"
        >
          <Save size={13} />
          Save now
        </button>
        <button
          type="button"
          onClick={onExport}
          className="inline-flex items-center gap-2 rounded-full bg-primary px-4 py-2.5 text-xs font-bold text-primary-foreground transition hover:bg-primary/90"
        >
          <Download size={13} />
          Export PDF
        </button>
        {saved && (
          <span className="text-[11px] font-semibold text-muted-foreground">{saved}</span>
        )}
      </div>
    </div>
  );
}
