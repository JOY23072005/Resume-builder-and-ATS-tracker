export const TEMPLATES = [
  { id: "classic", name: "Classic", description: "Traditional, recruiter-tested" },
  { id: "modern", name: "Modern", description: "Sharper headlines, same structure" },
  { id: "minimal", name: "Minimal", description: "Quiet rules, no colour blocks" },
];

export const DENSITIES = [
  { id: "compact", label: "Compact", hint: "Fits more on one page" },
  { id: "comfortable", label: "Comfortable", hint: "Balanced spacing" },
  { id: "spacious", label: "Spacious", hint: "Airy, editorial feel" },
];

// Keep these ids in step with backend/app/services/pdf/accents.py.
export const ACCENTS = [
  { id: "ink", label: "Ink", hex: "#1f2937" },
  { id: "navy", label: "Navy", hex: "#1e3a5f" },
  { id: "blue", label: "Blue", hex: "#2563eb" },
  { id: "teal", label: "Teal", hex: "#0f766e" },
  { id: "green", label: "Green", hex: "#15803d" },
  { id: "plum", label: "Plum", hex: "#5b21b6" },
];

export const DEFAULT_TEMPLATE = "classic";
export const DEFAULT_DENSITY = "comfortable";
export const DEFAULT_ACCENT = "blue";
