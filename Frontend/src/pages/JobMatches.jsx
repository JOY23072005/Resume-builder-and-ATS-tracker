import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  BriefcaseBusiness,
  Compass,
  RefreshCw,
  Search,
  Sparkles,
  Target,
} from "lucide-react";

import JobCard from "../components/ui/JobCard";
import { getAllResumes } from "../services/resume.service";
import { getJobMatches } from "../services/jobs.service";

export default function JobMatches() {
  const [resumes, setResumes] = useState([]);
  const [resumeId, setResumeId] = useState("");
  const [query, setQuery] = useState("");
  const [jobs, setJobs] = useState([]);
  const [keywords, setKeywords] = useState([]);
  const [source, setSource] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchMatches = async ({ nextResumeId = resumeId, nextQuery = query } = {}) => {
    setLoading(true);
    setError("");
    try {
      const data = await getJobMatches({
        resumeId: nextResumeId || undefined,
        query: nextQuery,
        limit: 18,
      });
      setJobs(data.jobs || []);
      setKeywords(data.profile_keywords || []);
      setSource(data.source || "");
    } catch {
      setError("We couldn't load matches right now. Try again in a moment.");
      setJobs([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;

    const boot = async () => {
      try {
        const res = await getAllResumes();
        if (!active) return;
        const list = res?.data?.resumes ?? [];
        setResumes(list);
        const first = list[0]?.id || "";
        setResumeId(first);
        await fetchMatches({ nextResumeId: first, nextQuery: "" });
      } catch {
        if (active) {
          setLoading(false);
          setError("We couldn't load your resumes. Try again in a moment.");
        }
      }
    };

    boot();
    return () => {
      active = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleSubmit = (event) => {
    event.preventDefault();
    fetchMatches();
  };

  return (
    <div className="container-page py-10 lg:py-12">
      <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-end">
        <div>
          <p className="eyebrow">
            <span className="h-1 w-6 rounded-full bg-accent" />
            Job matching
          </p>
          <h1 className="mt-3 max-w-2xl text-balance text-3xl font-extrabold tracking-tight sm:text-4xl">
            Roles ranked against{" "}
            <em className="font-display font-normal italic text-primary">
              your resume.
            </em>
          </h1>
          <p className="mt-3 max-w-xl text-sm leading-relaxed text-muted-foreground">
            Live listings from Remotive and Arbeitnow, scored on the skills and
            titles already in your resume. Match scores are a starting point — the
            original posting is the source of truth.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          {resumes[0] && (
            <Link
              to={`/resume/${resumes[0].id}`}
              className="inline-flex items-center gap-2 rounded-full border border-border bg-card px-4 py-2.5 text-sm font-bold transition hover:border-primary/40"
            >
              <Sparkles size={15} />
              Tailor my resume
            </Link>
          )}
          <button
            type="button"
            onClick={() => fetchMatches()}
            disabled={loading}
            className="inline-flex items-center gap-2 rounded-full bg-primary px-5 py-2.5 text-sm font-bold text-primary-foreground transition hover:bg-primary/90 disabled:opacity-60"
          >
            <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
            Refresh
          </button>
        </div>
      </div>

      <form
        onSubmit={handleSubmit}
        className="mt-8 rounded-3xl border border-border bg-card p-4 sm:p-5"
      >
        <div className="grid gap-3 lg:grid-cols-[1fr_1.4fr_auto]">
          <label className="block">
            <span className="mb-1.5 block text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
              Resume to match
            </span>
            <select
              value={resumeId}
              onChange={(event) => {
                const next = event.target.value;
                setResumeId(next);
                fetchMatches({ nextResumeId: next });
              }}
              className="w-full rounded-2xl border border-border bg-surface/50 px-4 py-3 text-sm font-semibold outline-none transition focus:border-primary/50 focus:bg-card"
            >
              <option value="">No resume (search only)</option>
              {resumes.map((resume) => (
                <option key={resume.id} value={resume.id}>
                  {resume.title}
                </option>
              ))}
            </select>
          </label>

          <label className="block">
            <span className="mb-1.5 block text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
              Narrow it down (optional)
            </span>
            <div className="relative">
              <Search
                size={15}
                className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground"
              />
              <input
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder="e.g. backend, react, data analyst"
                className="w-full rounded-2xl border border-border bg-surface/50 py-3 pl-10 pr-4 text-sm outline-none transition placeholder:text-muted-foreground/70 focus:border-primary/50 focus:bg-card focus:ring-4 focus:ring-primary/10"
              />
            </div>
          </label>

          <div className="flex items-end">
            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-full bg-foreground px-6 py-3 text-sm font-bold text-background transition hover:bg-primary disabled:opacity-60 lg:w-auto"
            >
              Find matches
            </button>
          </div>
        </div>

        {keywords.length > 0 && (
          <div className="mt-4 flex flex-wrap items-center gap-1.5 border-t border-border pt-4">
            <span className="mr-1 inline-flex items-center gap-1 text-[10px] font-bold uppercase tracking-[0.12em] text-muted-foreground">
              <Target size={11} />
              Matching on
            </span>
            {keywords.slice(0, 12).map((keyword) => (
              <span
                key={keyword}
                className="rounded-full bg-primary/10 px-2 py-0.5 text-[10px] font-semibold text-primary"
              >
                {keyword}
              </span>
            ))}
            {keywords.length > 12 && (
              <span className="text-[10px] text-muted-foreground">
                +{keywords.length - 12} more
              </span>
            )}
          </div>
        )}
      </form>

      <div className="mt-8 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-lg font-extrabold tracking-tight">Your matches</h2>
          <p className="mt-1 text-[11px] text-muted-foreground">
            {loading
              ? "Scanning live listings…"
              : `${jobs.length} ${jobs.length === 1 ? "role" : "roles"} found${
                  source === "curated" ? " · curated fallback" : " · live listings"
                }`}
          </p>
        </div>
        <div className="flex items-center gap-3 text-[10px] font-semibold text-muted-foreground">
          <span className="inline-flex items-center gap-1.5">
            <span className="h-1.5 w-1.5 rounded-full bg-accent" /> 80%+ strong
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-1.5 w-1.5 rounded-full bg-primary/40" /> 55%+ fair
          </span>
        </div>
      </div>

      {error && (
        <div className="mt-4 rounded-2xl border border-red-500/20 bg-red-500/5 px-4 py-3 text-xs font-semibold text-red-500">
          {error}
        </div>
      )}

      {loading ? (
        <div className="mt-4 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {Array.from({ length: 6 }).map((_, index) => (
            <div
              key={index}
              className="h-60 animate-pulse rounded-3xl border border-border bg-card"
            />
          ))}
        </div>
      ) : jobs.length === 0 ? (
        <div className="mt-4 flex flex-col items-center justify-center rounded-3xl border-2 border-dashed border-border bg-card/50 px-6 py-16 text-center">
          <span className="grid h-12 w-12 place-items-center rounded-2xl bg-primary/10 text-primary">
            <Compass size={20} />
          </span>
          <h3 className="mt-4 text-sm font-extrabold">No matches yet</h3>
          <p className="mt-2 max-w-sm text-xs leading-relaxed text-muted-foreground">
            Add skills and a headline to your resume, or search for a role above.
            RAI needs a little signal to rank the listings.
          </p>
          <Link
            to="/dashboard"
            className="mt-5 inline-flex items-center gap-1.5 rounded-full bg-primary px-4 py-2 text-xs font-bold text-primary-foreground"
          >
            Go to dashboard
            <ArrowRight size={13} />
          </Link>
        </div>
      ) : (
        <div className="mt-4 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {jobs.map((job) => (
            <JobCard key={job.id} job={job} />
          ))}
        </div>
      )}

      {jobs.length > 0 && (
        <p className="mt-6 flex items-center justify-center gap-2 text-center text-[11px] text-muted-foreground">
          <BriefcaseBusiness size={12} />
          Listings are refreshed and cached for a few minutes. Always apply on the
          original site.
        </p>
      )}
    </div>
  );
}
