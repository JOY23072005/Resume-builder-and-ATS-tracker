import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowUpRight,
  BriefcaseBusiness,
  Clock3,
  FileText,
  LayoutTemplate,
  Plus,
  Sparkles,
  Trash2,
  X,
} from "lucide-react";

import { useAuth } from "../context/AuthContext";
import {
  createResume,
  deleteResume,
  getAllResumes,
} from "../services/resume.service";

function formatDate(value) {
  if (!value) return "Not saved yet";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Recently updated";
  return new Intl.DateTimeFormat("en", {
    day: "numeric",
    month: "short",
    year: "numeric",
  }).format(date);
}

function greeting() {
  const hour = new Date().getHours();
  if (hour < 12) return "Good morning";
  if (hour < 18) return "Good afternoon";
  return "Good evening";
}

function ResumeThumb({ template = "classic" }) {
  const accent =
    template === "modern" ? "bg-accent" : template === "minimal" ? "bg-foreground" : "bg-primary";

  return (
    <div className="relative aspect-[4/3] overflow-hidden rounded-2xl border border-border bg-surface/60 p-4">
      <div className="absolute inset-0 dot-grid opacity-40" />
      <div className="relative mx-auto h-full w-[78%] rounded-sm bg-white p-3 shadow-md transition duration-300 group-hover:-translate-y-1 group-hover:shadow-lg">
        <div className="flex items-start justify-between">
          <div>
            <div className="h-1.5 w-16 rounded-full bg-neutral-800" />
            <div className="mt-1 h-1 w-10 rounded-full bg-neutral-300" />
          </div>
          <div className={`h-3 w-3 rounded-full ${accent}`} />
        </div>
        <div className="mt-3 space-y-1">
          <div className="h-0.5 w-8 rounded-full bg-neutral-700" />
          <div className="h-0.5 w-full rounded-full bg-neutral-200" />
          <div className="h-0.5 w-[88%] rounded-full bg-neutral-200" />
          <div className="h-0.5 w-[72%] rounded-full bg-neutral-200" />
        </div>
        <div className="mt-2.5 space-y-1">
          <div className="h-0.5 w-10 rounded-full bg-neutral-700" />
          <div className="h-0.5 w-full rounded-full bg-neutral-200" />
          <div className="h-0.5 w-[82%] rounded-full bg-neutral-200" />
        </div>
        <div className="mt-2.5 flex gap-1">
          {[6, 8, 5, 7].map((width, index) => (
            <div
              key={index}
              className="h-1 rounded-full bg-neutral-200"
              style={{ width: `${width * 4}px` }}
            />
          ))}
        </div>
      </div>
      <span className="absolute bottom-3 right-3 rounded-full bg-card/90 px-2 py-1 text-[9px] font-bold uppercase tracking-[0.12em] text-muted-foreground backdrop-blur">
        {template}
      </span>
    </div>
  );
}

function StatCard({ icon: Icon, label, value, hint }) {
  return (
    <div className="rounded-2xl border border-border bg-card p-4">
      <div className="flex items-center justify-between">
        <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
          {label}
        </span>
        <span className="grid h-7 w-7 place-items-center rounded-lg bg-primary/10 text-primary">
          <Icon size={14} />
        </span>
      </div>
      <p className="mt-2 text-2xl font-extrabold tracking-tight">{value}</p>
      <p className="mt-0.5 text-[10px] text-muted-foreground">{hint}</p>
    </div>
  );
}

export default function Dashboard() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [resumes, setResumes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [creating, setCreating] = useState(false);
  const [showCreate, setShowCreate] = useState(false);
  const [title, setTitle] = useState("");
  const [confirmId, setConfirmId] = useState(null);

  const loadResumes = async () => {
    setLoading(true);
    try {
      const res = await getAllResumes();
      setResumes(res?.data?.resumes ?? []);
    } catch {
      setResumes([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;

    (async () => {
      try {
        const res = await getAllResumes();
        if (active) setResumes(res?.data?.resumes ?? []);
      } catch {
        if (active) setResumes([]);
      } finally {
        if (active) setLoading(false);
      }
    })();

    return () => {
      active = false;
    };
  }, []);

  const templates = useMemo(
    () => new Set(resumes.map((resume) => resume.template || "classic")).size,
    [resumes]
  );

  const latest = resumes[0]?.updated_at;

  const handleCreate = async (event) => {
    event.preventDefault();
    if (creating) return;
    setCreating(true);
    try {
      const res = await createResume({ title: title.trim() || undefined });
      const created = res?.data?.resume;
      if (created?.id) {
        navigate(`/resume/${created.id}`);
      } else {
        await loadResumes();
        setShowCreate(false);
      }
    } catch {
      // The service surfaces a toast.
    } finally {
      setCreating(false);
    }
  };

  const handleDelete = async (id) => {
    if (confirmId !== id) {
      setConfirmId(id);
      return;
    }
    setConfirmId(null);
    try {
      await deleteResume(id);
      setResumes((current) => current.filter((resume) => resume.id !== id));
    } catch {
      // The service surfaces a toast.
    }
  };

  const firstName = (user?.name || "there").split(" ")[0];

  return (
    <div className="container-page py-10 lg:py-12">
      <div className="flex flex-col justify-between gap-6 sm:flex-row sm:items-end">
        <div>
          <p className="eyebrow">
            <span className="h-1 w-6 rounded-full bg-accent" />
            Workspace
          </p>
          <h1 className="mt-3 text-3xl font-extrabold tracking-tight sm:text-4xl">
            {greeting()}, {firstName}.
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">
            Pick up a draft, or start something that gets read.
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <Link
            to="/jobs"
            className="inline-flex items-center gap-2 rounded-full border border-border bg-card px-4 py-2.5 text-sm font-bold transition hover:border-primary/40"
          >
            <BriefcaseBusiness size={15} />
            Job matches
          </Link>
          <button
            type="button"
            onClick={() => setShowCreate(true)}
            className="inline-flex items-center gap-2 rounded-full bg-primary px-5 py-2.5 text-sm font-bold text-primary-foreground shadow-sm shadow-primary/20 transition hover:bg-primary/90"
          >
            <Plus size={15} />
            New resume
          </button>
        </div>
      </div>

      <div className="mt-8 grid grid-cols-2 gap-3 lg:grid-cols-4">
        <StatCard
          icon={FileText}
          label="Resumes"
          value={resumes.length}
          hint={resumes.length === 1 ? "1 active draft" : "All your drafts"}
        />
        <StatCard
          icon={LayoutTemplate}
          label="Templates"
          value={templates || "—"}
          hint="Classic · Modern · Minimal"
        />
        <StatCard
          icon={Clock3}
          label="Last saved"
          value={latest ? formatDate(latest) : "—"}
          hint="Autosave is on"
        />
        <StatCard
          icon={Sparkles}
          label="AI tools"
          value="4"
          hint="Score, rewrite, summary, match"
        />
      </div>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1fr_320px]">
        <section>
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-extrabold tracking-tight">My resumes</h2>
            <span className="text-[11px] font-semibold text-muted-foreground">
              {resumes.length} {resumes.length === 1 ? "document" : "documents"}
            </span>
          </div>

          {loading ? (
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              {[0, 1].map((index) => (
                <div
                  key={index}
                  className="h-64 animate-pulse rounded-3xl border border-border bg-card"
                />
              ))}
            </div>
          ) : resumes.length === 0 ? (
            <button
              type="button"
              onClick={() => setShowCreate(true)}
              className="mt-4 flex w-full flex-col items-center justify-center gap-3 rounded-3xl border-2 border-dashed border-border bg-card/50 px-6 py-16 text-center transition hover:border-primary/40 hover:bg-card"
            >
              <span className="grid h-12 w-12 place-items-center rounded-2xl bg-primary/10 text-primary">
                <FileText size={20} />
              </span>
              <span className="text-sm font-extrabold">Create your first resume</span>
              <span className="max-w-xs text-xs leading-relaxed text-muted-foreground">
                Start blank or import an existing file. RAI will score it as you
                type.
              </span>
              <span className="mt-1 inline-flex items-center gap-1.5 rounded-full bg-primary px-4 py-2 text-xs font-bold text-primary-foreground">
                <Plus size={13} />
                New resume
              </span>
            </button>
          ) : (
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              {resumes.map((resume) => (
                <article
                  key={resume.id}
                  className="group rounded-3xl border border-border bg-card p-4 transition duration-300 hover:-translate-y-1 hover:border-primary/30 hover:shadow-soft"
                >
                  <Link to={`/resume/${resume.id}`} className="block">
                    <ResumeThumb template={resume.template} />
                    <div className="mt-4">
                      <h3 className="truncate text-sm font-extrabold">
                        {resume.title}
                      </h3>
                      <p className="mt-1 text-[11px] text-muted-foreground">
                        Updated {formatDate(resume.updated_at)}
                      </p>
                    </div>
                  </Link>

                  <div className="mt-4 flex items-center justify-between border-t border-border pt-3">
                    <Link
                      to={`/resume/${resume.id}`}
                      className="inline-flex items-center gap-1.5 text-[11px] font-bold text-primary"
                    >
                      Open editor
                      <ArrowUpRight size={13} />
                    </Link>
                    <button
                      type="button"
                      onClick={() => handleDelete(resume.id)}
                      className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1.5 text-[10px] font-bold transition ${
                        confirmId === resume.id
                          ? "bg-red-500/10 text-red-500"
                          : "text-muted-foreground hover:bg-muted hover:text-foreground"
                      }`}
                    >
                      <Trash2 size={12} />
                      {confirmId === resume.id ? "Confirm" : "Delete"}
                    </button>
                  </div>
                </article>
              ))}

              <button
                type="button"
                onClick={() => setShowCreate(true)}
                className="flex min-h-[240px] flex-col items-center justify-center gap-2 rounded-3xl border-2 border-dashed border-border bg-card/40 p-6 text-center transition hover:border-primary/40 hover:bg-card"
              >
                <span className="grid h-10 w-10 place-items-center rounded-xl bg-primary/10 text-primary">
                  <Plus size={18} />
                </span>
                <span className="text-xs font-bold">New resume</span>
                <span className="text-[10px] text-muted-foreground">
                  Start from a clean page
                </span>
              </button>
            </div>
          )}
        </section>

        <aside className="space-y-4">
          <div className="relative overflow-hidden rounded-3xl bg-primary p-6 text-primary-foreground">
            <div className="absolute inset-0 dot-grid opacity-10" />
            <div className="relative">
              <span className="grid h-10 w-10 place-items-center rounded-xl bg-accent text-accent-foreground">
                <BriefcaseBusiness size={18} />
              </span>
              <h3 className="mt-4 text-xl font-extrabold">Roles that fit you</h3>
              <p className="mt-2 text-[12px] leading-relaxed text-primary-foreground/70">
                Live listings ranked against your latest resume. See the match
                before you tailor.
              </p>
              <Link
                to="/jobs"
                className="mt-5 inline-flex items-center gap-1.5 rounded-full bg-accent px-4 py-2 text-[11px] font-bold text-accent-foreground"
              >
                View job matches
                <ArrowUpRight size={12} />
              </Link>
            </div>
          </div>

          <div className="rounded-3xl border border-border bg-card p-6">
            <span className="grid h-10 w-10 place-items-center rounded-xl bg-primary/10 text-primary">
              <Sparkles size={18} />
            </span>
            <h3 className="mt-4 text-base font-extrabold">AI studio</h3>
            <p className="mt-2 text-[12px] leading-relaxed text-muted-foreground">
              Open any resume to score it against a job description, rewrite a
              section or draft a summary.
            </p>
            {resumes[0] ? (
              <Link
                to={`/resume/${resumes[0].id}`}
                className="mt-4 inline-flex items-center gap-1.5 text-[11px] font-bold text-primary"
              >
                Continue {resumes[0].title}
                <ArrowUpRight size={12} />
              </Link>
            ) : (
              <button
                type="button"
                onClick={() => setShowCreate(true)}
                className="mt-4 inline-flex items-center gap-1.5 text-[11px] font-bold text-primary"
              >
                Create a resume first
                <ArrowUpRight size={12} />
              </button>
            )}
          </div>

          <div className="rounded-3xl border border-border bg-surface/60 p-6">
            <p className="text-[10px] font-bold uppercase tracking-[0.16em] text-muted-foreground">
              A small reminder
            </p>
            <p className="mt-2 text-[13px] font-semibold leading-relaxed">
              Tailoring beats volume. One resume that matches the role is worth
              ten generic sends.
            </p>
          </div>
        </aside>
      </div>

      {showCreate && (
        <div className="fixed inset-0 z-[60] grid place-items-center bg-foreground/40 p-4 backdrop-blur-sm">
          <div className="w-full max-w-sm rounded-3xl border border-border bg-card p-6 shadow-lift">
            <div className="flex items-start justify-between">
              <div>
                <p className="eyebrow">New document</p>
                <h2 className="mt-2 text-xl font-extrabold">Name your resume</h2>
              </div>
              <button
                type="button"
                onClick={() => setShowCreate(false)}
                className="grid h-8 w-8 place-items-center rounded-full border border-border text-muted-foreground hover:bg-surface"
                aria-label="Close"
              >
                <X size={15} />
              </button>
            </div>

            <form onSubmit={handleCreate} className="mt-5 space-y-4">
              <label className="block">
                <span className="mb-1.5 block text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                  Resume title
                </span>
                <input
                  autoFocus
                  value={title}
                  onChange={(event) => setTitle(event.target.value)}
                  placeholder="Backend roles · 2026"
                  className="w-full rounded-2xl border border-border bg-surface/50 px-4 py-3 text-sm outline-none transition focus:border-primary/50 focus:bg-card focus:ring-4 focus:ring-primary/10"
                />
              </label>

              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => setShowCreate(false)}
                  className="flex-1 rounded-full border border-border px-4 py-2.5 text-sm font-bold transition hover:bg-surface"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={creating}
                  className="flex-1 rounded-full bg-primary px-4 py-2.5 text-sm font-bold text-primary-foreground transition hover:bg-primary/90 disabled:opacity-60"
                >
                  {creating ? "Creating…" : "Create resume"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
