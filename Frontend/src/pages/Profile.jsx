import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowUpRight,
  BriefcaseBusiness,
  CalendarDays,
  FileText,
  Mail,
  ShieldCheck,
  Sparkles,
  User as UserIcon,
} from "lucide-react";

import { useAuth } from "../context/AuthContext";
import { getAllResumes } from "../services/resume.service";

function initials(name = "") {
  return name
    .split(" ")
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join("");
}

function formatDate(value) {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "—";
  return new Intl.DateTimeFormat("en", {
    month: "long",
    day: "numeric",
    year: "numeric",
  }).format(date);
}

export default function Profile() {
  const { user } = useAuth();
  const [resumes, setResumes] = useState([]);

  useEffect(() => {
    getAllResumes()
      .then((res) => setResumes(res?.data?.resumes ?? []))
      .catch(() => setResumes([]));
  }, []);

  return (
    <div className="container-page py-10 lg:py-12">
      <p className="eyebrow">
        <span className="h-1 w-6 rounded-full bg-accent" />
        Profile
      </p>
      <h1 className="mt-3 text-3xl font-extrabold tracking-tight sm:text-4xl">
        Your account, in one place.
      </h1>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
        <section className="overflow-hidden rounded-3xl border border-border bg-card">
          <div className="relative h-28 bg-primary">
            <div className="absolute inset-0 dot-grid opacity-15" />
            <div className="absolute -right-10 -top-12 h-40 w-40 rounded-full bg-accent/25 blur-2xl" />
          </div>
          <div className="px-6 pb-7">
            <div className="-mt-10 flex items-end justify-between gap-4">
              {user?.avatar_url ? (
                <img
                  src={user.avatar_url}
                  alt=""
                  className="h-20 w-20 rounded-3xl border-4 border-card object-cover shadow-md"
                />
              ) : (
                <div className="grid h-20 w-20 place-items-center rounded-3xl border-4 border-card bg-accent text-xl font-extrabold text-accent-foreground shadow-md">
                  {initials(user?.name) || <UserIcon size={24} />}
                </div>
              )}
              <span className="mb-1 inline-flex items-center gap-1.5 rounded-full bg-primary/10 px-3 py-1 text-[10px] font-bold text-primary">
                <ShieldCheck size={12} />
                Verified account
              </span>
            </div>

            <h2 className="mt-4 text-2xl font-extrabold tracking-tight">
              {user?.name || "RAI member"}
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">{user?.email}</p>

            <div className="mt-6 grid gap-3 sm:grid-cols-2">
              <div className="rounded-2xl bg-surface/60 p-4">
                <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                  Member since
                </p>
                <p className="mt-1.5 flex items-center gap-1.5 text-sm font-bold">
                  <CalendarDays size={14} className="text-primary" />
                  {formatDate(user?.created_at)}
                </p>
              </div>
              <div className="rounded-2xl bg-surface/60 p-4">
                <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                  Resumes
                </p>
                <p className="mt-1.5 flex items-center gap-1.5 text-sm font-bold">
                  <FileText size={14} className="text-primary" />
                  {resumes.length} {resumes.length === 1 ? "document" : "documents"}
                </p>
              </div>
            </div>

            <div className="mt-6 flex flex-wrap gap-2">
              <Link
                to="/dashboard"
                className="inline-flex items-center gap-2 rounded-full bg-primary px-5 py-2.5 text-sm font-bold text-primary-foreground transition hover:bg-primary/90"
              >
                Open dashboard
                <ArrowUpRight size={14} />
              </Link>
              <Link
                to="/settings"
                className="inline-flex items-center gap-2 rounded-full border border-border px-5 py-2.5 text-sm font-bold transition hover:bg-surface"
              >
                Account settings
              </Link>
            </div>
          </div>
        </section>

        <aside className="space-y-4">
          <div className="rounded-3xl border border-border bg-card p-6">
            <span className="grid h-10 w-10 place-items-center rounded-xl bg-primary/10 text-primary">
              <Mail size={18} />
            </span>
            <h3 className="mt-4 text-base font-extrabold">Sign-in details</h3>
            <dl className="mt-4 space-y-3 text-[12px]">
              <div className="flex items-center justify-between gap-4">
                <dt className="text-muted-foreground">Email</dt>
                <dd className="truncate font-semibold">{user?.email}</dd>
              </div>
              <div className="flex items-center justify-between gap-4">
                <dt className="text-muted-foreground">Method</dt>
                <dd className="font-semibold">
                  {user?.avatar_url ? "Google or email" : "Email + OTP"}
                </dd>
              </div>
              <div className="flex items-center justify-between gap-4">
                <dt className="text-muted-foreground">Email status</dt>
                <dd className="inline-flex items-center gap-1 font-semibold text-primary">
                  <ShieldCheck size={12} />
                  Verified
                </dd>
              </div>
            </dl>
          </div>

          <div className="relative overflow-hidden rounded-3xl bg-primary p-6 text-primary-foreground">
            <div className="absolute inset-0 dot-grid opacity-10" />
            <div className="relative">
              <span className="grid h-10 w-10 place-items-center rounded-xl bg-accent text-accent-foreground">
                <BriefcaseBusiness size={18} />
              </span>
              <h3 className="mt-4 text-lg font-extrabold">Put the profile to work</h3>
              <p className="mt-2 text-[12px] leading-relaxed text-primary-foreground/70">
                Your latest resume powers the match scores on the jobs page. Keep
                skills and titles current for sharper results.
              </p>
              <Link
                to="/jobs"
                className="mt-4 inline-flex items-center gap-1.5 rounded-full bg-accent px-4 py-2 text-[11px] font-bold text-accent-foreground"
              >
                View matches
                <ArrowUpRight size={12} />
              </Link>
            </div>
          </div>

          <div className="rounded-3xl border border-border bg-surface/60 p-6">
            <p className="flex items-center gap-2 text-[11px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
              <Sparkles size={12} />
              Good to know
            </p>
            <p className="mt-2 text-[12px] leading-relaxed text-muted-foreground">
              Profile details come from your sign-in provider. To change your email
              or display name, update the linked Google account and sign in again.
            </p>
          </div>
        </aside>
      </div>
    </div>
  );
}
