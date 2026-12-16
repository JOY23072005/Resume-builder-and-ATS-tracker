import { useEffect, useState } from "react";
import { Check, Loader2, Sparkles, WandSparkles, X } from "lucide-react";
import toast from "react-hot-toast";

import { reviewResume } from "../../services/ai.service";
import ScoreRing from "../ui/ScoreRing";

const PRIMARY_BTN =
  "inline-flex items-center gap-2 rounded-full bg-primary px-4 py-2.5 text-[11px] font-bold text-primary-foreground transition hover:bg-primary/90 disabled:opacity-60";

const LOADING_STEPS = [
  {
    label: "Reading the job description",
    hint: "Pulling out required and preferred skills",
  },
  {
    label: "Matching title & education",
    hint: "Comparing title words and degree level",
  },
  {
    label: "Reviewing every bullet & paragraph",
    hint: "Flagging weak verbs, buzzwords and long lines",
  },
  {
    label: "Scoring & drafting safe rewrites",
    hint: "Measuring each fix with the real scorer",
  },
];

function applyFixes(data, fixes) {
  const next = JSON.parse(JSON.stringify(data || {}));

  for (const fix of fixes) {
    if (fix.section === "basics" && fix.field === "summary") {
      next.basics = { ...(next.basics || {}), summary: fix.suggestion };
      continue;
    }

    if (fix.field !== "points" || !Array.isArray(next[fix.section])) continue;
    const item = next[fix.section][fix.item_index];
    if (!item) continue;

    const points = Array.isArray(item.points) ? item.points : [];
    while (points.length <= fix.point_index) points.push("");
    points[fix.point_index] = fix.suggestion;
    item.points = points;
  }

  return next;
}

function verdictFor(score) {
  if (score >= 80) return "Strong match";
  if (score >= 60) return "Getting close";
  return "Needs work";
}

function MatchBlock({ label, matched, children }) {
  return (
    <div className="rounded-2xl border border-border bg-surface/40 p-3">
      <div className="flex items-center justify-between gap-2">
        <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
          {label}
        </p>
        <span
          className={`shrink-0 rounded-full px-2 py-0.5 text-[10px] font-bold ${
            matched
              ? "bg-primary/10 text-primary"
              : "bg-red-500/10 text-red-500"
          }`}
        >
          {matched ? "Matched" : "Not matched"}
        </span>
      </div>
      <div className="mt-2 space-y-1.5">{children}</div>
    </div>
  );
}

function DetailLine({ label, value }) {
  if (!value) return null;
  return (
    <p className="text-[11px] leading-relaxed text-muted-foreground">
      <span className="font-bold text-foreground/80">{label}:</span> {value}
    </p>
  );
}

function ReviewLoader() {
  const [step, setStep] = useState(0);

  useEffect(() => {
    const timer = setInterval(() => {
      setStep((current) => Math.min(current + 1, LOADING_STEPS.length - 1));
    }, 1800);
    return () => clearInterval(timer);
  }, []);

  const active = LOADING_STEPS[step];

  return (
    <div
      role="status"
      aria-live="polite"
      className="rounded-2xl border border-border bg-surface/50 p-4"
    >
      <div className="flex items-center gap-3">
        <span className="relative grid h-9 w-9 shrink-0 place-items-center rounded-full bg-primary/10 text-primary">
          <span className="absolute inset-0 animate-ping rounded-full bg-primary/15" />
          <Sparkles size={15} className="relative animate-pulse" />
        </span>
        <div className="min-w-0">
          <p className="text-xs font-extrabold">{active.label}…</p>
          <p className="mt-0.5 text-[10px] text-muted-foreground">
            {active.hint}
          </p>
        </div>
      </div>

      <div className="mt-3 h-1 overflow-hidden rounded-full bg-border">
        <span className="ai-progress block h-full w-1/3 rounded-full bg-primary" />
      </div>

      <ol className="mt-3 space-y-1.5">
        {LOADING_STEPS.map((item, index) => {
          const done = index < step;
          const current = index === step;
          return (
            <li
              key={item.label}
              className={`flex items-center gap-2 text-[10px] transition-colors ${
                done
                  ? "font-semibold text-primary"
                  : current
                    ? "font-bold text-foreground"
                    : "text-muted-foreground/70"
              }`}
            >
              {done ? (
                <Check size={11} />
              ) : current ? (
                <Loader2 size={11} className="animate-spin" />
              ) : (
                <span className="h-1.5 w-1.5 rounded-full bg-current opacity-40" />
              )}
              {item.label}
            </li>
          );
        })}
      </ol>
    </div>
  );
}

export default function AiStudio({ resumeId, resumeData, setResumeData }) {
  const [jobDescription, setJobDescription] = useState("");
  const [loading, setLoading] = useState(false);

  const [review, setReview] = useState(null);
  const [fixStatus, setFixStatus] = useState({});

  const pendingFixes = review
    ? review.fixes.filter((fix) => !fixStatus[fix.id])
    : [];
  const boostEarned = review
    ? review.fixes.reduce(
        (sum, fix) =>
          sum + (fixStatus[fix.id] === "accepted" ? fix.boost : 0),
        0
      )
    : 0;
  const displayScore = review
    ? Math.min(100, (review.score || 0) + boostEarned)
    : 0;
  const potentialScore = review
    ? Math.min(100, review.potential_score || review.score || 0)
    : 0;
  const ceiling =
    review && review.ceiling > potentialScore ? review.ceiling : 0;
  const gaps = review?.gaps || [];

  const runReview = async () => {
    if (!jobDescription.trim()) {
      toast.error("Paste a job description first.");
      return;
    }
    setLoading(true);
    try {
      const result = await reviewResume(resumeId, jobDescription, resumeData);
      setReview(result);
      setFixStatus({});
    } catch {
      // Service surfaces a toast.
    } finally {
      setLoading(false);
    }
  };

  const acceptFix = (fix) => {
    if (fixStatus[fix.id]) return;
    setResumeData((current) => applyFixes(current, [fix]));
    setFixStatus((current) => ({ ...current, [fix.id]: "accepted" }));
    toast.success(`Fix applied · +${fix.boost} pts`);
  };

  const dismissFix = (fix) => {
    setFixStatus((current) => ({ ...current, [fix.id]: "dismissed" }));
  };

  const acceptAll = () => {
    if (!review || pendingFixes.length === 0) return;

    const fixes = pendingFixes;
    const gained =
      Math.min(
        100,
        (review.score || 0) +
          boostEarned +
          fixes.reduce((sum, fix) => sum + fix.boost, 0)
      ) - displayScore;

    setResumeData((current) => applyFixes(current, fixes));
    setFixStatus((current) => {
      const next = { ...current };
      for (const fix of fixes) next[fix.id] = "accepted";
      return next;
    });
    toast.success(
      `${fixes.length} ${fixes.length === 1 ? "fix" : "fixes"} applied${
        gained > 0 ? ` · +${gained} pts` : ""
      }`
    );
  };

  const visibleFixes = review
    ? review.fixes.filter((fix) => fixStatus[fix.id] !== "dismissed")
    : [];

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
              ATS job match score &amp; one-click fixes
            </p>
          </div>
        </div>
        <span className="rounded-full border border-border px-2.5 py-1 text-[10px] font-bold text-muted-foreground">
          ATS check
        </span>
      </div>

      <div className="space-y-4 p-4">
        <label className="block">
          <span className="mb-1.5 block text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
            Job description (required)
          </span>
          <textarea
            rows={4}
            value={jobDescription}
            onChange={(event) => setJobDescription(event.target.value)}
            placeholder="Paste the role you're targeting. RAI uses it for keywords, not for inventing experience."
            className="w-full resize-y rounded-2xl border border-border bg-surface/50 p-3 text-xs leading-relaxed outline-none transition placeholder:text-muted-foreground/70 focus:border-primary/50 focus:bg-card focus:ring-4 focus:ring-primary/10"
          />
        </label>

        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={runReview}
            disabled={loading}
            className={PRIMARY_BTN}
          >
            {loading ? (
              <Loader2 size={13} className="animate-spin" />
            ) : (
              <WandSparkles size={13} />
            )}
            {loading ? "Scoring…" : "Score & suggest fixes"}
          </button>
          <span className="text-[10px] text-muted-foreground">
            0–100 ATS match · accept fixes to raise it
          </span>
        </div>

        {loading ? (
          <ReviewLoader />
        ) : review ? (
          <div className="space-y-4">
            <div className="flex items-center gap-4 rounded-2xl bg-surface/50 p-4">
              <ScoreRing
                value={displayScore}
                size={88}
                stroke={8}
                label="Match score"
              />
              <div className="min-w-0">
                <p className="text-xs font-extrabold">
                  {verdictFor(displayScore)}
                </p>
                {review.summary && (
                  <p className="mt-1 text-[11px] leading-relaxed text-muted-foreground">
                    {review.summary}
                  </p>
                )}
                <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
                  {boostEarned > 0 && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-primary/10 px-2 py-0.5 text-[10px] font-bold text-primary">
                      <Sparkles size={10} />
                      +{boostEarned} pts from applied fixes
                    </span>
                  )}
                  {potentialScore > displayScore && (
                    <span className="rounded-full border border-border px-2 py-0.5 text-[10px] font-semibold text-muted-foreground">
                      Up to {potentialScore} with all fixes
                    </span>
                  )}
                  {ceiling > potentialScore && (
                    <span className="rounded-full border border-border px-2 py-0.5 text-[10px] font-semibold text-muted-foreground">
                      Rewording ceiling {ceiling}
                    </span>
                  )}
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <MatchBlock
                label="Job title match"
                matched={review.job_title?.matched}
              >
                <DetailLine
                  label="Current"
                  value={review.job_title?.current}
                />
                <DetailLine
                  label="Required"
                  value={review.job_title?.expected}
                />
                {review.job_title?.note && (
                  <p className="text-[10px] leading-relaxed text-muted-foreground">
                    {review.job_title.note}
                  </p>
                )}
              </MatchBlock>

              <MatchBlock
                label="Education match"
                matched={review.education?.matched}
              >
                <DetailLine
                  label="Current"
                  value={review.education?.current}
                />
                <DetailLine
                  label="Required"
                  value={review.education?.expected}
                />
                {review.education?.note && (
                  <p className="text-[10px] leading-relaxed text-muted-foreground">
                    {review.education.note}
                  </p>
                )}
              </MatchBlock>

              <MatchBlock
                label="Hard skills match"
                matched={review.skills?.matched}
              >
                <div className="flex flex-wrap gap-1.5">
                  {(review.skills?.matched_keywords || [])
                    .slice(0, 12)
                    .map((keyword) => (
                      <span
                        key={`matched-${keyword}`}
                        className="inline-flex items-center gap-1 rounded-full bg-primary/10 px-2 py-0.5 text-[10px] font-semibold text-primary"
                      >
                        <Check size={10} />
                        {keyword}
                      </span>
                    ))}
                  {(review.skills?.missing_keywords || [])
                    .slice(0, 12)
                    .map((keyword) => (
                      <span
                        key={`missing-${keyword}`}
                        className="inline-flex items-center gap-1 rounded-full border border-border px-2 py-0.5 text-[10px] font-semibold text-muted-foreground"
                      >
                        <X size={10} />
                        {keyword}
                      </span>
                    ))}
                </div>
              </MatchBlock>
            </div>

            {gaps.length > 0 && (
              <div className="rounded-2xl border border-border bg-surface/40 p-3">
                <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                  What&apos;s holding it back
                </p>
                <ul className="mt-1.5 space-y-1">
                  {gaps.map((gap) => (
                    <li
                      key={gap}
                      className="flex gap-1.5 text-[11px] leading-relaxed text-muted-foreground"
                    >
                      <span className="mt-1 h-1 w-1 shrink-0 rounded-full bg-muted-foreground/50" />
                      {gap}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            <div className="space-y-2">
              <div className="flex items-center justify-between gap-2">
                <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                  Suggested fixes ({visibleFixes.length})
                </p>
                {pendingFixes.length > 0 && (
                  <button
                    type="button"
                    onClick={acceptAll}
                    className="rounded-full border border-primary/30 bg-primary/5 px-3 py-1.5 text-[10px] font-bold text-primary transition hover:bg-primary/10"
                  >
                    Accept all
                  </button>
                )}
              </div>

              {review.fixes.length === 0 ? (
                <p className="rounded-2xl border border-dashed border-border p-4 text-center text-[11px] text-muted-foreground">
                  No fixes needed — your resume already lines up well with this
                  role.
                </p>
              ) : visibleFixes.length === 0 ? (
                <p className="rounded-2xl border border-dashed border-border p-4 text-center text-[11px] text-muted-foreground">
                  All suggestions reviewed. Run the check again after your next
                  edits.
                </p>
              ) : (
                <ul className="space-y-2">
                  {visibleFixes.map((fix) => {
                    const applied = fixStatus[fix.id] === "accepted";
                    return (
                      <li
                        key={fix.id}
                        className={`space-y-2 rounded-2xl border p-3 transition ${
                          applied
                            ? "border-primary/30 bg-primary/5"
                            : "border-border bg-surface/40"
                        }`}
                      >
                        <div className="flex items-center justify-between gap-2">
                          <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                            {fix.label}
                          </p>
                          <span className="shrink-0 rounded-full bg-primary/10 px-2 py-0.5 text-[10px] font-bold text-primary">
                            +{fix.boost} pts
                          </span>
                        </div>

                        <p className="rounded-xl border border-red-500/20 bg-red-500/5 px-3 py-2 text-[11px] leading-relaxed text-muted-foreground">
                          {fix.original}
                        </p>
                        <p className="rounded-xl border border-primary/25 bg-primary/5 px-3 py-2 text-[11px] leading-relaxed">
                          {fix.suggestion}
                        </p>
                        {fix.reason && (
                          <p className="text-[10px] leading-relaxed text-muted-foreground">
                            {fix.reason}
                          </p>
                        )}

                        {applied ? (
                          <p className="inline-flex items-center gap-1 text-[10px] font-bold text-primary">
                            <Check size={11} />
                            Applied · +{fix.boost} pts
                          </p>
                        ) : (
                          <div className="flex items-center gap-1.5">
                            <button
                              type="button"
                              onClick={() => acceptFix(fix)}
                              className="inline-flex items-center gap-1 rounded-full bg-primary px-3 py-1.5 text-[10px] font-bold text-primary-foreground transition hover:bg-primary/90"
                            >
                              <Check size={11} />
                              Accept
                            </button>
                            <button
                              type="button"
                              onClick={() => dismissFix(fix)}
                              className="inline-flex items-center gap-1 rounded-full border border-border px-3 py-1.5 text-[10px] font-bold text-muted-foreground transition hover:border-red-500/30 hover:text-red-500"
                            >
                              <X size={11} />
                              Dismiss
                            </button>
                          </div>
                        )}
                      </li>
                    );
                  })}
                </ul>
              )}
            </div>
          </div>
        ) : (
          <p className="rounded-2xl border border-dashed border-border p-4 text-center text-[11px] text-muted-foreground">
            Paste a job description above, then score to see your ATS match
            breakdown and one-click fixes for each bullet and paragraph.
          </p>
        )}
      </div>
    </div>
  );
}
