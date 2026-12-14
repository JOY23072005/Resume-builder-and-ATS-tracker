export default function TemplateSelector({ resumeData, setResumeData }) {
  const templates = [
    { id: "classic", name: "Classic", description: "Traditional, recruiter-tested" },
    { id: "modern", name: "Modern", description: "Sharper headlines, same structure" },
  ];

  const active = resumeData.template || "classic";

  return (
    <div>
      <p className="mb-2 text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
        Template
      </p>

      <div className="grid gap-2 sm:grid-cols-2">
        {templates.map((template) => {
          const selected = active === template.id;
          return (
            <button
              key={template.id}
              type="button"
              onClick={() =>
                setResumeData({ ...resumeData, template: template.id })
              }
              className={`rounded-2xl border p-4 text-left transition ${
                selected
                  ? "border-primary bg-primary/5 ring-2 ring-primary/10"
                  : "border-border hover:bg-surface"
              }`}
            >
              <span className="flex items-center justify-between">
                <span className="text-xs font-extrabold">{template.name}</span>
                <span
                  className={`h-2 w-2 rounded-full ${
                    selected ? "bg-primary" : "bg-border"
                  }`}
                />
              </span>
              <span className="mt-1 block text-[10px] text-muted-foreground">
                {template.description}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
