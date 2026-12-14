import { useState } from "react";
import {
  Check,
  Copy,
  ScanSearch,
  Sparkles,
  WandSparkles,
} from "lucide-react";
import toast from "react-hot-toast";

import { generateSummary, scoreResume, suggestSection } from "../../services/ai.service";
import ScoreRing from "../ui/ScoreRing";

const TABS = [
  { id: "summary", label: "Summary", icon: Sparkles },
  { id: "ats", label: "ATS check", icon: ScanSearch },
  { id: "bullets", label: "Bullets", icon: WandSparkles },
];

const SECTIONS = ["experience", "projects", "skills", "achievements"];

export default function AiStudio({ resumeId, resumeData, setResumeData }) {
  const [tab, setTab] = useState("summary");
  const [jobDescription, setJobDescription] = useState("");
  const [loading, setLoading] = useState(false);

  const [summary, setSummary] = useState("");
  const [ats, setAts] = useState(null);
  const [section, setSection] = useState("experience");
  const [suggestions, setSuggestions] = useState([]);

  const runSummary = async () => {
    setLoading(true);
    try {
      const result = await generateSummary(resumeId, jobDescription);
      setSummary(result.summary || "");
    } catch {
      // Service surfaces a toast.
    } finally {
      setLoading(false);
    }
  };

  const applySummary = () => {
    if (!summary.trim()) return;
    setResumeData((current) => ({
      ...current,
      basics: { ...(current.basics || {}), summary: summary.trim() },
    }));
    toast.success("Summary added to your resume");
  };

  const runAts = async () => {
    if (!jobDescription.trim()) {
      toast.error("Paste a job description first.");
      return;
    }
    setLoading(true);
    try {
      const result = await scoreResume(resumeId, jobDescription);
      setAts(result);
    } catch {
      // Service surfaces a toast.
    } finally {
      setLoading(false);
    }
  };

  const runSuggestions = async () => {
    setLoading(true);
    try {
      const result = await suggestSection(resumeId, section, jobDescription);
      setSuggestions(result.suggestions || []);
    } catch {
      // Service surfaces a toast.
    } finally {
      setLoading(false);
    }
  };

  const copySuggestion = async (text) => {
    try {
      await navigator.clipboard.writeText(text);
      toast.success("Copied — paste it into the section editor");
    } catch {
      toast.error("Copy failed. Select the text instead.");
    }
  };

  return (
    <div className="rounded-3xl border border-border bg-card">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border p-4">
        <div className="flex items-center gap-2">
          <span className="grid h-8 w-8 place-items-center rounded-lg bg-primary/10 text-primary">
            <Sparkles size={15} />
          </span>
          <div>
            <p className="text-xs font-extrabold">AI studio</p>
            <p className="text-[10px] text-muted-foreground">
              Grounded in your resume facts
            </p>
          </div>
        </div>
        <div className="flex rounded-full bg-surface p-1">
          {TABS.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setTab(item.id)}
              className={`inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-[11px] font-bold transition ${
                tab === item.id
                  ? "bg-primary text-primary-foreground"
                  : "text-muted-foreground hover:text-foreground"
              }`}
            >
              <item.icon size={12} />
              {item.label}
            </button>
          ))}
        </div>
      </div>

      <div className="p-4">
        {tab !== "summary" && (
          <label className="mb-3 block">
            <span className="mb-1.5 block text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
              Job description {tab === "ats" ? "(required)" : "(optional)"}
            </span>
            <textarea
              rows={4}
              value={jobDescription}
              onChange={(event) => setJobDescription(event.target.value)}
              placeholder="Paste the role you're targeting. RAI uses it for keywords, not for inventing experience."
              className="w-full resize-y rounded-2xl border border-border bg-surface/50 p-3 text-xs leading-relaxed outline-none transition placeholder:text-muted-foreground/70 focus:border-primary/50 focus:bg-card focus:ring-4 focus:ring-primary/10"
            />
          </label>
        )}

        {tab === "summary" && (
          <div className="space-y-3">
            <p className="text-[12px] leading-relaxed text-muted-foreground">
              Draft a 2–3 sentence professional summary using only what's already in
              this resume.
            </p>
            <button
              type="button"
              onClick={runSummary}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-full bg-primary px-4 py-2.5 text-[11px] font-bold text-primary-foreground transition hover:bg-primary/90 disabled:opacity-60"
            >
              <Sparkles size={13} />
              {loading ? "Writing…" : "Generate summary"}
            </button>

            {summary && (
              <div className="rounded-2xl border border-border bg-surface/50 p-4">
                <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                  Draft
                </p>
                <p className="mt-2 text-[12px] leading-relaxed">{summary}</p>
                <div className="mt-3 flex gap-2">
                  <button
                    type="button"
                    onClick={applySummary}
                    className="inline-flex items-center gap-1.5 rounded-full bg-primary px-3 py-1.5 text-[10px] font-bold text-primary-foreground"
                  >
                    <Check size={11} />
                    Apply to resume
                  </button>
                  <button
                    type="button"
                    onClick={() => copySuggestion(summary)}
                    className="inline-flex items-center gap-1.5 rounded-full border border-border px-3 py-1.5 text-[10px] font-bold"
                  >
                    <Copy size={11} />
                    Copy
                  </button>
                </div>
              </div>
            )}

            {resumeData?.basics?.summary && !summary && (
              <p className="rounded-2xl border border-border bg-surface/40 p-3 text-[11px] leading-relaxed text-muted-foreground">
                <span className="font-bold text-foreground">Current summary:</span>{" "}
                {resumeData.basics.summary}
              </p>
            )}
          </div>
        )}

        {tab === "ats" && (
          <div className="space-y-3">
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={runAts}
                disabled={loading}
                className="inline-flex items-center gap-2 rounded-full bg-primary px-4 py-2.5 text-[11px] font-bold text-primary-foreground transition hover:bg-primary/90 disabled:opacity-60"
              >
                <ScanSearch size={13} />
                {loading ? "Scoring…" : "Score my resume"}
              </button>
              <span className="text-[10px] text-muted-foreground">
                0–100, ATS-style
              </span>
            </div>

            {ats ? (
              <div className="space-y-3">
                <div className="flex items-center gap-4 rounded-2xl bg-surface/50 p-4">
                  <ScoreRing value={ats.score} size={82} stroke={7} label="Score" />
                  <div className="min-w-0">
                    <p className="text-xs font-extrabold">
                      {ats.score >= 80
                        ? "Strong match"
                        : ats.score >= 60
                        ? "Getting close"
                        : "Needs work"}
                    </p>
                    <p className="mt-1 text-[11px] leading-relaxed text-muted-foreground">
                      {ats.matched_keywords?.length || 0} keywords matched ·{" "}
                      {ats.missing_keywords?.length || 0} missing
                    </p>
                  </div>
                </div>

                {ats.matched_keywords?.length > 0 && (
                  <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                      Matched
                    </p>
                    <div className="mt-1.5 flex flex-wrap gap-1.5">
                      {ats.matched_keywords.slice(0, 10).map((keyword) => (
                        <span
                          key={keyword}
                          className="rounded-full bg-primary/10 px-2 py-0.5 text-[10px] font-semibold text-primary"
                        >
                          {keyword}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {ats.missing_keywords?.length > 0 && (
                  <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                      Missing
                    </p>
                    <div className="mt-1.5 flex flex-wrap gap-1.5">
                      {ats.missing_keywords.slice(0, 10).map((keyword) => (
                        <span
                          key={keyword}
                          className="rounded-full border border-border px-2 py-0.5 text-[10px] font-semibold text-muted-foreground"
                        >
                          {keyword}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                {ats.suggestions?.length > 0 && (
                  <div>
                    <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                      Suggestions
                    </p>
                    <ul className="mt-1.5 space-y-1.5">
                      {ats.suggestions.map((suggestion) => (
                        <li
                          key={suggestion}
                          className="rounded-xl bg-surface/50 px-3 py-2 text-[11px] leading-relaxed text-muted-foreground"
                        >
                          {suggestion}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ) : (
              <p className="rounded-2xl border border-dashed border-border p-4 text-center text-[11px] text-muted-foreground">
                Paste a job description above, then score to see matched keywords
                and what's missing.
              </p>
            )}
          </div>
        )}

        {tab === "bullets" && (
          <div className="space-y-3">
            <div className="flex flex-wrap items-center gap-2">
              <select
                value={section}
                onChange={(event) => setSection(event.target.value)}
                className="rounded-full border border-border bg-surface/50 px-3 py-2 text-[11px] font-bold outline-none"
              >
                {SECTIONS.map((option) => (
                  <option key={option} value={option}>
                    {option.charAt(0).toUpperCase() + option.slice(1)}
                  </option>
                ))}
              </select>
              <button
                type="button"
                onClick={runSuggestions}
                disabled={loading}
                className="inline-flex items-center gap-2 rounded-full bg-primary px-4 py-2 text-[11px] font-bold text-primary-foreground transition hover:bg-primary/90 disabled:opacity-60"
              >
                <WandSparkles size={13} />
                {loading ? "Rewriting…" : "Rewrite bullets"}
              </button>
            </div>

            {suggestions.length > 0 ? (
              <ul className="space-y-2">
                {suggestions.map((suggestion, index) => (
                  <li
                    key={`${suggestion}-${index}`}
                    className="group flex items-start justify-between gap-2 rounded-2xl border border-border bg-surface/40 p-3"
                  >
                    <p className="text-[11px] leading-relaxed">{suggestion}</p>
                    <button
                      type="button"
                      onClick={() => copySuggestion(suggestion)}
                      className="grid h-6 w-6 shrink-0 place-items-center rounded-lg text-muted-foreground transition hover:bg-card hover:text-foreground"
                      aria-label="Copy suggestion"
                    >
                      <Copy size={12} />
                    </button>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="rounded-2xl border border-dashed border-border p-4 text-center text-[11px] text-muted-foreground">
                Rewrites stay factual. Copy a stronger bullet into the section
                editor, then tweak the wording.
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
