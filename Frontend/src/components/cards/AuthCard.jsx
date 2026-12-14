import BrandMark from "../ui/BrandMark";
import ScoreRing from "../ui/ScoreRing";
import { Check, Sparkles } from "lucide-react";

const HIGHLIGHTS = [
  "ATS score with matched and missing keywords",
  "AI rewrites that stay true to your experience",
  "Live job matches ranked against your resume",
];

export default function AuthCard({ title, subtitle, eyebrow = "Welcome to RAI", children }) {
  return (
    <div className="container-page grid flex-1 items-center gap-12 py-10 lg:grid-cols-[1fr_0.95fr] lg:py-16">
      <div className="mx-auto w-full max-w-md">
        <div className="mb-10">
          <BrandMark />
        </div>
        <p className="eyebrow">{eyebrow}</p>
        <h1 className="mt-3 text-4xl font-extrabold tracking-tight sm:text-[42px]">
          {title}
        </h1>
        <p className="mt-3 text-sm leading-relaxed text-muted-foreground">
          {subtitle}
        </p>

        <div className="mt-8">{children}</div>

        <p className="mt-8 text-center text-[11px] leading-relaxed text-muted-foreground">
          Protected by encrypted sessions. By continuing you agree to the RAI
          terms and privacy policy.
        </p>
      </div>

      <aside className="relative hidden overflow-hidden rounded-4xl bg-primary p-9 text-primary-foreground shadow-lift lg:block">
        <div className="absolute inset-0 dot-grid opacity-15" />
        <div className="absolute -right-20 -top-24 h-64 w-64 rounded-full bg-accent/25 blur-3xl" />
        <div className="relative">
          <div className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/10 px-3 py-1.5 text-[10px] font-bold uppercase tracking-[0.16em]">
            <Sparkles size={12} />
            Your unfair advantage
          </div>

          <h2 className="mt-7 font-display text-[42px] leading-[1.05]">
            Less guessing.
            <br />
            <em className="text-accent">More interviews.</em>
          </h2>

          <ul className="mt-8 space-y-3">
            {HIGHLIGHTS.map((item) => (
              <li key={item} className="flex items-start gap-3 text-sm leading-snug text-primary-foreground/85">
                <span className="mt-0.5 grid h-5 w-5 shrink-0 place-items-center rounded-full bg-accent text-accent-foreground">
                  <Check size={12} strokeWidth={3} />
                </span>
                {item}
              </li>
            ))}
          </ul>

          <div className="mt-9 rounded-3xl border border-white/15 bg-white/10 p-5 backdrop-blur">
            <div className="flex items-center gap-5">
              <div className="rounded-2xl bg-white p-2">
                <ScoreRing value={94} size={82} stroke={7} label="ATS" />
              </div>
              <div>
                <p className="text-sm font-bold">Strong match</p>
                <p className="mt-1 text-xs leading-relaxed text-primary-foreground/70">
                  Your experience aligns with 18 of 21 keywords in this role.
                </p>
                <div className="mt-3 flex flex-wrap gap-1.5">
                  {["Python", "FastAPI", "SQL"].map((tag) => (
                    <span
                      key={tag}
                      className="rounded-full bg-accent/20 px-2 py-0.5 text-[10px] font-semibold text-accent"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </div>

          <p className="mt-8 text-xs leading-relaxed text-primary-foreground/60">
            “The score told me exactly what to fix. Two rewrites later I had
            three callbacks.”
            <span className="mt-2 block font-semibold text-primary-foreground/85">
              Beta user · Backend engineer
            </span>
          </p>
        </div>
      </aside>
    </div>
  );
}
