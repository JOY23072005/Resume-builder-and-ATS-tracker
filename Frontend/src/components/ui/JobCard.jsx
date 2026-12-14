import {
  ArrowUpRight,
  Building2,
  MapPin,
  Wifi,
  Banknote,
} from "lucide-react";
import { Link } from "react-router-dom";

function scoreTone(score) {
  if (score >= 80) return "bg-accent text-accent-foreground";
  if (score >= 55) return "bg-primary/10 text-primary";
  return "bg-muted text-muted-foreground";
}

const CTA_CLASS =
  "inline-flex items-center gap-1 rounded-full bg-foreground px-3.5 py-2 text-[11px] font-bold text-background transition hover:bg-primary";

function JobCta({ url, label = "View role" }) {
  const content = (
    <>
      {label}
      <ArrowUpRight size={13} />
    </>
  );

  if (url?.startsWith("/")) {
    return (
      <Link to={url} className={CTA_CLASS}>
        {content}
      </Link>
    );
  }

  return (
    <a href={url} target="_blank" rel="noreferrer noopener" className={CTA_CLASS}>
      {content}
    </a>
  );
}

export default function JobCard({ job, compact = false }) {
  const initial = (job.company || "R").charAt(0).toUpperCase();
  const score = Number(job.match_score) || 0;

  return (
    <article
      className={`group flex h-full flex-col rounded-3xl border border-border bg-card p-5 transition duration-300 hover:-translate-y-1 hover:border-primary/30 hover:shadow-soft ${
        compact ? "p-4" : "sm:p-6"
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          {job.logo ? (
            <img
              src={job.logo}
              alt=""
              loading="lazy"
              className="h-11 w-11 rounded-2xl border border-border bg-surface object-contain p-1.5"
            />
          ) : (
            <div className="grid h-11 w-11 place-items-center rounded-2xl bg-primary/10 text-sm font-extrabold text-primary">
              {initial}
            </div>
          )}
          <div className="min-w-0">
            <h3 className="truncate text-[15px] font-bold leading-tight">
              {job.title}
            </h3>
            <p className="mt-1 flex items-center gap-1.5 truncate text-xs text-muted-foreground">
              <Building2 size={12} />
              {job.company}
            </p>
          </div>
        </div>

        {job.match_score !== undefined && (
          <span
            className={`shrink-0 rounded-full px-2.5 py-1 text-[11px] font-extrabold ${scoreTone(
              score
            )}`}
            title="Match against your resume"
          >
            {score}% match
          </span>
        )}
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-x-3 gap-y-1.5 text-[11px] text-muted-foreground">
        {job.location && (
          <span className="inline-flex items-center gap-1">
            <MapPin size={11} />
            {job.location}
          </span>
        )}
        {job.remote && (
          <span className="inline-flex items-center gap-1">
            <Wifi size={11} />
            Remote
          </span>
        )}
        {job.salary && (
          <span className="inline-flex items-center gap-1">
            <Banknote size={11} />
            {job.salary}
          </span>
        )}
      </div>

      {!compact && job.description && (
        <p className="mt-3 line-clamp-2 text-[13px] leading-relaxed text-muted-foreground">
          {job.description}
        </p>
      )}

      {job.tags?.length > 0 && (
        <div className="mt-4 flex flex-wrap gap-1.5">
          {job.tags.slice(0, compact ? 3 : 5).map((tag) => (
            <span
              key={tag}
              className="rounded-full border border-border bg-surface/70 px-2 py-0.5 text-[10px] font-semibold text-muted-foreground"
            >
              {tag}
            </span>
          ))}
        </div>
      )}

      {job.matched_skills?.length > 0 && (
        <p className="mt-3 text-[11px] text-muted-foreground">
          <span className="font-semibold text-foreground">Matched:</span>{" "}
          {job.matched_skills.join(" · ")}
        </p>
      )}

      <div className="mt-auto flex items-center justify-between gap-3 pt-5">
        <span className="text-[10px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">
          {job.source}
          {job.posted_at ? ` · ${String(job.posted_at).slice(0, 10)}` : ""}
        </span>
        <JobCta url={job.url} />
      </div>
    </article>
  );
}
