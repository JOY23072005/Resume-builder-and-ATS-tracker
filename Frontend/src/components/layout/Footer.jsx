import { Link } from "react-router-dom";
import { ArrowUpRight, Sparkles } from "lucide-react";

import BrandMark from "../ui/BrandMark";

const COLUMNS = [
  {
    title: "Product",
    links: [
      { label: "AI resume builder", to: "/#features" },
      { label: "ATS score", to: "/#ats" },
      { label: "Job matches", to: "/jobs" },
      { label: "Templates", to: "/#templates" },
    ],
  },
  {
    title: "Workspace",
    links: [
      { label: "Dashboard", to: "/dashboard" },
      { label: "My resumes", to: "/dashboard" },
      { label: "Profile", to: "/profile" },
      { label: "Settings", to: "/settings" },
    ],
  },
  {
    title: "Get started",
    links: [
      { label: "Create an account", to: "/signup" },
      { label: "Log in", to: "/login" },
      { label: "Forgot password", to: "/forgot-password" },
      { label: "FAQ", to: "/#faq" },
    ],
  },
];

export default function Footer() {
  return (
    <footer className="mt-24 border-t border-border bg-surface/50">
      <div className="container-page py-14">
        <div className="grid gap-12 lg:grid-cols-[1.5fr_2fr]">
          <div>
            <BrandMark />
            <p className="mt-5 max-w-sm text-sm leading-relaxed text-muted-foreground">
              RAI turns your real experience into an ATS-ready resume, then shows
              you the roles where it actually fits. Calm, fast and a little bit
              ruthless about keywords.
            </p>

            <Link
              to="/signup"
              className="mt-6 inline-flex items-center gap-2 rounded-full border border-border bg-card px-4 py-2.5 text-xs font-bold transition hover:border-primary/40"
            >
              <Sparkles size={13} />
              Build your first resume
              <ArrowUpRight size={13} />
            </Link>
          </div>

          <div className="grid grid-cols-2 gap-8 sm:grid-cols-3">
            {COLUMNS.map((column) => (
              <div key={column.title}>
                <p className="text-[10px] font-bold uppercase tracking-[0.18em] text-muted-foreground">
                  {column.title}
                </p>
                <ul className="mt-4 space-y-2.5">
                  {column.links.map((link) => (
                    <li key={link.label}>
                      <Link
                        to={link.to}
                        className="text-[13px] font-medium text-muted-foreground transition hover:text-foreground"
                      >
                        {link.label}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>
        </div>

        <div className="mt-12 flex flex-col gap-3 border-t border-border pt-6 text-[11px] text-muted-foreground sm:flex-row sm:items-center sm:justify-between">
          <p>© {new Date().getFullYear()} RAI · Resume Builder AI. All rights reserved.</p>
          <p className="flex items-center gap-2">
            <span className="h-1.5 w-1.5 rounded-full bg-primary" />
            Designed for humans. Read by bots.
          </p>
        </div>
      </div>
    </footer>
  );
}
