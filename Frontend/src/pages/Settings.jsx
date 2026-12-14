import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  ArrowUpRight,
  Check,
  LogOut,
  Moon,
  ShieldCheck,
  Sun,
  Trash2,
} from "lucide-react";

import { useAuth } from "../context/AuthContext";

function applyTheme(theme) {
  const root = document.documentElement;
  if (theme === "dark") {
    root.classList.add("dark");
  } else {
    root.classList.remove("dark");
  }
  localStorage.setItem("theme", theme);
}

export default function Settings() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [theme, setTheme] = useState(
    () => localStorage.getItem("theme") || "light"
  );

  useEffect(() => {
    applyTheme(theme);
  }, [theme]);

  const handleLogout = async () => {
    await logout();
    navigate("/");
  };

  return (
    <div className="container-page py-10 lg:py-12">
      <p className="eyebrow">
        <span className="h-1 w-6 rounded-full bg-accent" />
        Settings
      </p>
      <h1 className="mt-3 text-3xl font-extrabold tracking-tight sm:text-4xl">
        Make RAI feel like yours.
      </h1>

      <div className="mt-8 grid gap-6 lg:grid-cols-[1fr_320px]">
        <div className="space-y-4">
          <section className="rounded-3xl border border-border bg-card p-6">
            <h2 className="text-lg font-extrabold">Appearance</h2>
            <p className="mt-1 text-xs text-muted-foreground">
              Both themes use the same high-contrast, ATS-safe preview.
            </p>

            <div className="mt-5 grid gap-3 sm:grid-cols-2">
              {[
                { id: "light", label: "Paper", icon: Sun, hint: "Warm cream + teal" },
                { id: "dark", label: "Ink", icon: Moon, hint: "Deep green + lime" },
              ].map((option) => (
                <button
                  key={option.id}
                  type="button"
                  onClick={() => setTheme(option.id)}
                  className={`flex items-center gap-3 rounded-2xl border p-4 text-left transition ${
                    theme === option.id
                      ? "border-primary bg-primary/5 ring-2 ring-primary/15"
                      : "border-border hover:bg-surface"
                  }`}
                >
                  <span
                    className={`grid h-10 w-10 place-items-center rounded-xl ${
                      theme === option.id
                        ? "bg-primary text-primary-foreground"
                        : "bg-surface text-muted-foreground"
                    }`}
                  >
                    <option.icon size={17} />
                  </span>
                  <span className="flex-1">
                    <span className="block text-sm font-bold">{option.label}</span>
                    <span className="mt-0.5 block text-[11px] text-muted-foreground">
                      {option.hint}
                    </span>
                  </span>
                  {theme === option.id && (
                    <Check size={16} className="text-primary" />
                  )}
                </button>
              ))}
            </div>
          </section>

          <section className="rounded-3xl border border-border bg-card p-6">
            <h2 className="text-lg font-extrabold">Account</h2>
            <p className="mt-1 text-xs text-muted-foreground">
              Your session is protected by an encrypted, HTTP-only cookie.
            </p>

            <div className="mt-5 divide-y divide-border rounded-2xl border border-border">
              <div className="flex items-center justify-between gap-4 p-4">
                <div>
                  <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                    Email
                  </p>
                  <p className="mt-1 truncate text-sm font-semibold">{user?.email}</p>
                </div>
                <span className="inline-flex items-center gap-1 rounded-full bg-primary/10 px-2.5 py-1 text-[10px] font-bold text-primary">
                  <ShieldCheck size={11} />
                  Verified
                </span>
              </div>
              <div className="flex items-center justify-between gap-4 p-4">
                <div>
                  <p className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
                    Sign out
                  </p>
                  <p className="mt-1 text-sm font-semibold">End this session</p>
                </div>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="inline-flex items-center gap-1.5 rounded-full border border-border px-3.5 py-2 text-[11px] font-bold transition hover:bg-surface"
                >
                  <LogOut size={12} />
                  Log out
                </button>
              </div>
            </div>
          </section>

          <section className="rounded-3xl border border-border bg-surface/50 p-6">
            <h2 className="text-lg font-extrabold">Privacy</h2>
            <p className="mt-2 text-xs leading-relaxed text-muted-foreground">
              Resumes are private to your account by default. Public sharing is
              opt-in per resume and can be switched off at any time from the editor.
              Transactional email is used only for verification and password resets.
            </p>
            <Link
              to="/dashboard"
              className="mt-4 inline-flex items-center gap-1.5 text-[11px] font-bold text-primary"
            >
              Manage my resumes
              <ArrowUpRight size={12} />
            </Link>
          </section>
        </div>

        <aside className="space-y-4">
          <div className="rounded-3xl border border-border bg-card p-6">
            <h3 className="text-sm font-extrabold">About RAI</h3>
            <p className="mt-2 text-[12px] leading-relaxed text-muted-foreground">
              Resume Builder AI combines ATS scoring, grounded AI rewriting, clean
              PDF export and profile-aware job matching in one workspace.
            </p>
            <dl className="mt-4 space-y-2 text-[11px]">
              <div className="flex justify-between gap-3">
                <dt className="text-muted-foreground">Version</dt>
                <dd className="font-semibold">1.0</dd>
              </div>
              <div className="flex justify-between gap-3">
                <dt className="text-muted-foreground">API</dt>
                <dd className="font-semibold">FastAPI</dd>
              </div>
              <div className="flex justify-between gap-3">
                <dt className="text-muted-foreground">Storage</dt>
                <dd className="font-semibold">Aiven PostgreSQL</dd>
              </div>
            </dl>
          </div>

          <div className="rounded-3xl border border-red-500/20 bg-red-500/5 p-6">
            <p className="flex items-center gap-2 text-[11px] font-bold uppercase tracking-[0.14em] text-red-500">
              <Trash2 size={12} />
              Danger zone
            </p>
            <p className="mt-2 text-[12px] leading-relaxed text-muted-foreground">
              Account deletion isn't self-serve yet. Contact support if you need your
              account and resumes removed.
            </p>
          </div>
        </aside>
      </div>
    </div>
  );
}
