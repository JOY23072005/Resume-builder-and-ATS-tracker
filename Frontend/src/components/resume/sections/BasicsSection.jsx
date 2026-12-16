import { X } from "lucide-react";

export default function BasicsSection({ resumeData, setResumeData }) {
  const basics = resumeData.basics || {};
  const links = basics.links || [];

  const updateField = (field, value) => {
    setResumeData({
      ...resumeData,
      basics: {
        ...basics,
        [field]: value,
      },
    });
  };

  const updateLinks = (next) => updateField("links", next);

  const addLink = () => {
    updateLinks([...links, { label: "", url: "" }]);
  };

  const updateLink = (index, field, value) => {
    updateLinks(
      links.map((link, i) => (i === index ? { ...link, [field]: value } : link))
    );
  };

  const removeLink = (index) => {
    updateLinks(links.filter((_, i) => i !== index));
  };

  return (
    <div className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block">
          <span className="field-label">Name</span>
          <input
            className="field"
            placeholder="Your full name"
            value={basics.name || ""}
            onChange={(e) => updateField("name", e.target.value)}
          />
        </label>

        <label className="block">
          <span className="field-label">Email</span>
          <input
            className="field"
            type="email"
            placeholder="you@example.com"
            value={basics.email || ""}
            onChange={(e) => updateField("email", e.target.value)}
          />
        </label>
      </div>

      <label className="block">
        <span className="field-label">Phone</span>
        <input
          className="field"
          placeholder="+1 555 0100"
          value={basics.phone || ""}
          onChange={(e) => updateField("phone", e.target.value)}
        />
      </label>

      <div className="space-y-2">
        <span className="field-label">Links</span>

        {links.map((link, index) => (
          <div key={index} className="grid gap-2 sm:grid-cols-[minmax(0,0.8fr)_minmax(0,1.2fr)]">
            <input
              className="field"
              placeholder="LinkedIn / GitHub / Portfolio"
              value={link.label || ""}
              onChange={(e) => updateLink(index, "label", e.target.value)}
            />
            <div className="flex items-center gap-1">
              <input
                className="field"
                placeholder="https://..."
                value={link.url || ""}
                onChange={(e) => updateLink(index, "url", e.target.value)}
              />
              <button
                type="button"
                className="grid h-8 w-8 shrink-0 place-items-center rounded-lg text-muted-foreground transition hover:bg-red-500/10 hover:text-red-500"
                onClick={() => removeLink(index)}
                aria-label={`Remove link ${index + 1}`}
              >
                <X size={14} />
              </button>
            </div>
          </div>
        ))}

        <button type="button" className="btn-ghost" onClick={addLink}>
          + Add link
        </button>
      </div>

      <label className="block">
        <span className="field-label">Summary</span>
        <textarea
          className="field resize-y"
          rows={4}
          placeholder="Two or three lines on what you do and the impact you have."
          value={basics.summary || ""}
          onChange={(e) => updateField("summary", e.target.value)}
        />
      </label>
    </div>
  );
}
