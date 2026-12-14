import { Link } from "react-router-dom";
import {
  ArrowRight,
  ArrowUpRight,
  BriefcaseBusiness,
  Check,
  CircleDashed,
  FileText,
  ScanSearch,
  ShieldCheck,
  Sparkles,
  Star,
  Target,
  WandSparkles,
} from "lucide-react";

import { useAuth } from "../context/AuthContext";
import JobCard from "../components/ui/JobCard";
import Reveal from "../components/ui/Reveal";
import ScoreRing from "../components/ui/ScoreRing";

const SAMPLE_JOBS = [
  {
    id: "preview-backend",
    title: "Backend Engineer, Platform",
    company: "Cobalt Systems",
    location: "Remote · Worldwide",
    remote: true,
    url: "/jobs",
    tags: ["Python", "FastAPI", "PostgreSQL"],
    description:
      "Design reliable APIs and data pipelines. Own services end to end, from schema design to observability.",
    salary: "$110k – $145k",
    source: "Remotive",
    match_score: 94,
    matched_skills: ["Python", "FastAPI", "PostgreSQL"],
  },
  {
    id: "preview-frontend",
    title: "Senior Frontend Engineer",
    company: "Northstar Labs",
    location: "Remote · Europe",
    remote: true,
    url: "/jobs",
    tags: ["React", "TypeScript", "Design Systems"],
    description:
      "Build polished product interfaces. Own design-system components, accessibility and performance.",
    salary: "$120k – $150k",
    source: "Arbeitnow",
    match_score: 88,
    matched_skills: ["React", "TypeScript"],
  },
  {
    id: "preview-data",
    title: "Data Analyst",
    company: "Tessellate",
    location: "Remote · US",
    remote: true,
    url: "/jobs",
    tags: ["SQL", "Python", "Tableau"],
    description:
      "Turn product and revenue data into decisions. Build SQL models and partner with go-to-market teams.",
    salary: "$95k – $120k",
    source: "Curated",
    match_score: 81,
    matched_skills: ["SQL", "Python"],
  },
];

const COMPANIES = [
  "Google",
  "Stripe",
  "Notion",
  "Vercel",
  "Figma",
  "Amazon",
  "Linear",
  "Shopify",
  "Datadog",
  "Canva",
];

const FEATURES = [
  {
    icon: WandSparkles,
    title: "AI that writes like you",
    body: "Turn plain bullets into specific, metric-led lines. RAI only uses facts already in your resume, so nothing sounds invented.",
    tone: "bg-primary text-primary-foreground",
  },
  {
    icon: ScanSearch,
    title: "Score before you apply",
    body: "Get an ATS-style score, matched keywords and the exact gaps to close for each job description.",
    tone: "bg-accent text-accent-foreground",
  },
  {
    icon: BriefcaseBusiness,
    title: "Jobs matched to your resume",
    body: "Live remote roles from Remotive and Arbeitnow, ranked against your skills — not just a keyword search.",
    tone: "bg-foreground text-background",
  },
  {
    icon: FileText,
    title: "Templates that parse cleanly",
    body: "Single-column, recruiter-friendly layouts with real typography. No tables, no text boxes, no ATS surprises.",
    tone: "bg-card text-foreground",
  },
];

const STEPS = [
  {
    number: "01",
    title: "Start from what you have",
    body: "Build from scratch or upload an existing PDF/DOCX. RAI turns the mess into structured sections.",
  },
  {
    number: "02",
    title: "Score and sharpen",
    body: "Paste a job description. See the match, the missing keywords and AI rewrites you can accept in one click.",
  },
  {
    number: "03",
    title: "Apply where you fit",
    body: "Open your ranked job matches, tailor the resume and export a clean PDF when it feels right.",
  },
];

const TESTIMONIALS = [
  {
    quote:
      "The ATS score told me exactly what to fix. Two rewrites later I had three callbacks — after months of silence.",
    name: "Marcus T.",
    role: "Backend engineer",
    initials: "MT",
  },
  {
    quote:
      "It feels like an editor, not a template factory. My resume still sounds like me, just sharper.",
    name: "Priya S.",
    role: "Product designer",
    initials: "PS",
  },
  {
    quote:
      "The job matches were the surprise. I stopped applying to everything and focused on roles that actually fit.",
    name: "Lena K.",
    role: "New grad · data",
    initials: "LK",
  },
];

const FAQS = [
  {
    q: "How does the ATS score actually work?",
    a: "RAI compares your resume with a target job description using the same signals an applicant tracking system looks for: section structure, contact details, role keywords, measurable outcomes and readable formatting. You get a 0–100 score plus the exact keywords you matched and missed.",
  },
  {
    q: "Will the AI invent experience I don't have?",
    a: "No. The prompts are constrained to facts already present in your resume. Suggestions reframe and tighten your real work — they never add companies, dates, technologies or metrics that aren't there.",
  },
  {
    q: "Where do the job matches come from?",
    a: "We pull live roles from public job boards (Remotive and Arbeitnow), normalise them, and rank them against keywords extracted from your resume. If a provider is unavailable, a curated set keeps the page useful. Always apply on the original posting.",
  },
  {
    q: "Can I import my current resume?",
    a: "Yes. PDF, DOCX, DOC, TXT and TeX uploads are parsed into structured sections, so you can start from the resume you already have instead of retyping it.",
  },
  {
    q: "Is my resume data private?",
    a: "Your resumes belong to your account and are only readable by you. Public sharing is off by default and only happens when you explicitly enable it. Transactional email is used for verification and password resets only.",
  },
  {
    q: "Can I export a real PDF?",
    a: "Yes. Export renders the same template you see in the editor to a print-quality PDF, with fonts and spacing handled server-side.",
  },
];

function Pill({ children, className = "" }) {
  return (
    <span
      className={`inline-flex items-center gap-2 rounded-full border border-border bg-card px-3 py-1.5 text-[11px] font-bold ${className}`}
    >
      {children}
    </span>
  );
}

function SectionIntro({ eyebrow, title, emphasis, body, align = "left" }) {
  return (
    <div className={align === "center" ? "mx-auto max-w-3xl text-center" : "max-w-2xl"}>
      <p className="eyebrow">
        <span className="h-1 w-6 rounded-full bg-accent" />
        {eyebrow}
      </p>
      <h2 className="mt-4 text-balance text-4xl font-extrabold leading-[1.05] sm:text-5xl">
        {title}{" "}
        {emphasis && (
          <em className="font-display font-normal text-primary">{emphasis}</em>
        )}
      </h2>
      {body && (
        <p className="mt-5 text-pretty text-[15px] leading-relaxed text-muted-foreground">
          {body}
        </p>
      )}
    </div>
  );
}

function HeroPreview() {
  return (
    <div className="relative mx-auto w-full max-w-[540px]">
      <div className="absolute -left-10 top-16 h-56 w-56 rounded-full bg-accent/50 blur-3xl" />
      <div className="absolute -right-8 bottom-10 h-48 w-48 rounded-full bg-primary/25 blur-3xl" />

      <div
        className="relative mx-auto w-[86%] animate-float rounded-[26px] border border-border bg-card p-6 shadow-lift sm:p-7"
        style={{ "--float-rotate": "-2deg" }}
      >
        <div className="flex items-start justify-between">
          <div>
            <p className="text-[9px] font-bold uppercase tracking-[0.2em] text-muted-foreground">
              Curriculum vitae
            </p>
            <h3 className="mt-2 text-2xl font-extrabold tracking-tight">Alex Morgan</h3>
            <p className="mt-1 text-xs font-semibold text-primary">
              Senior Product Engineer
            </p>
          </div>
          <span className="grid h-10 w-10 place-items-center rounded-xl bg-primary/10 text-xs font-extrabold text-primary">
            AM
          </span>
        </div>

        <div className="mt-4 flex flex-wrap gap-1.5">
          {["React", "TypeScript", "Python"].map((tag) => (
            <span
              key={tag}
              className="rounded-full bg-surface px-2 py-0.5 text-[9px] font-semibold text-muted-foreground"
            >
              {tag}
            </span>
          ))}
        </div>

        <div className="mt-5 space-y-3">
          <div>
            <p className="text-[9px] font-extrabold uppercase tracking-[0.18em] text-muted-foreground">
              Experience
            </p>
            <div className="mt-2 space-y-2">
              <div>
                <div className="flex items-baseline justify-between gap-3">
                  <p className="text-xs font-bold">Senior Product Engineer · Linear</p>
                  <span className="shrink-0 text-[8px] text-muted-foreground">2023–Now</span>
                </div>
                <div className="mt-1.5 space-y-1">
                  <div className="h-1.5 w-full rounded-full bg-surface" />
                  <div className="h-1.5 w-[88%] rounded-full bg-surface" />
                  <div className="h-1.5 w-[72%] rounded-full bg-accent/70" />
                </div>
              </div>
              <div>
                <div className="flex items-baseline justify-between gap-3">
                  <p className="text-xs font-bold">Product Engineer · Notion</p>
                  <span className="shrink-0 text-[8px] text-muted-foreground">2021–2023</span>
                </div>
                <div className="mt-1.5 space-y-1">
                  <div className="h-1.5 w-full rounded-full bg-surface" />
                  <div className="h-1.5 w-[64%] rounded-full bg-surface" />
                </div>
              </div>
            </div>
          </div>

          <div>
            <p className="text-[9px] font-extrabold uppercase tracking-[0.18em] text-muted-foreground">
              Education
            </p>
            <div className="mt-2 flex items-baseline justify-between gap-3">
              <p className="text-xs font-bold">BSc Computer Science</p>
              <span className="text-[8px] text-muted-foreground">2017–2021</span>
            </div>
            <div className="mt-1.5 h-1.5 w-[58%] rounded-full bg-surface" />
          </div>
        </div>
      </div>

      <div className="absolute -right-2 top-2 z-10 w-[190px] animate-float-delayed rounded-2xl border border-border bg-card p-3.5 shadow-soft sm:-right-6">
        <div className="flex items-center gap-3">
          <ScoreRing value={94} size={62} stroke={6} label="ATS" />
          <div>
            <p className="text-[11px] font-extrabold">Strong match</p>
            <p className="mt-0.5 text-[9px] leading-snug text-muted-foreground">
              18 of 21 keywords found
            </p>
          </div>
        </div>
        <div className="mt-2.5 space-y-1">
          <p className="flex items-center gap-1 text-[9px] text-muted-foreground">
            <Check size={9} className="text-primary" /> Python · FastAPI
          </p>
          <p className="flex items-center gap-1 text-[9px] text-muted-foreground">
            <Check size={9} className="text-primary" /> React · SQL
          </p>
          <p className="flex items-center gap-1 text-[9px] text-muted-foreground">
            <CircleDashed size={9} /> Add: GraphQL
          </p>
        </div>
      </div>

      <div className="absolute -left-3 bottom-4 z-10 w-[215px] rounded-2xl border border-border bg-card p-3.5 shadow-soft sm:-left-8">
        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <span className="grid h-8 w-8 place-items-center rounded-xl bg-primary text-[10px] font-extrabold text-primary-foreground">
              CS
            </span>
            <div>
              <p className="text-[10px] font-extrabold leading-tight">
                Backend Engineer
              </p>
              <p className="text-[8px] text-muted-foreground">Cobalt · Remote</p>
            </div>
          </div>
          <span className="rounded-full bg-accent px-2 py-0.5 text-[8px] font-extrabold text-accent-foreground">
            94%
          </span>
        </div>
        <div className="mt-2.5 h-1 w-full overflow-hidden rounded-full bg-surface">
          <div className="h-full w-[94%] rounded-full bg-primary" />
        </div>
      </div>
    </div>
  );
}

export default function Home() {
  const { user } = useAuth();
  const primaryTo = user ? "/dashboard" : "/signup";

  return (
    <div className="overflow-hidden">
      {/* ---------------------------------------------------------------- Hero */}
      <section className="relative">
        <div className="pointer-events-none absolute inset-0 grid-lines opacity-60" />
        <div className="pointer-events-none absolute -right-32 top-10 h-[420px] w-[420px] rounded-full bg-accent/25 blur-[110px]" />
        <div className="pointer-events-none absolute -left-24 top-52 h-[360px] w-[360px] rounded-full bg-primary/15 blur-[100px]" />

        <div className="container-page relative grid items-center gap-14 pb-20 pt-14 lg:grid-cols-[1.02fr_0.98fr] lg:gap-8 lg:pb-28 lg:pt-20">
          <div className="animate-rise">
            <Pill className="border-primary/20 bg-primary/5 text-primary">
              <Sparkles size={12} />
              AI job matching is live
              <span className="ml-1 h-1 w-1 rounded-full bg-primary" />
            </Pill>

            <h1 className="mt-6 text-balance text-[44px] font-extrabold leading-[0.98] tracking-[-0.045em] sm:text-6xl lg:text-[70px]">
              Your experience is good.
              <br />
              Make it{" "}
              <em className="font-display font-normal italic text-primary">undeniable.</em>
            </h1>

            <p className="mt-6 max-w-xl text-pretty text-[15px] leading-relaxed text-muted-foreground sm:text-base">
              RAI scores your resume the way an ATS does, rewrites the weak parts
              with AI, and matches you to roles that actually fit. One calm
              workspace, zero guesswork.
            </p>

            <div className="mt-8 flex flex-col gap-3 sm:flex-row">
              <Link
                to={primaryTo}
                className="inline-flex items-center justify-center gap-2 rounded-full bg-primary px-7 py-4 text-sm font-bold text-primary-foreground shadow-lg shadow-primary/20 transition hover:-translate-y-0.5 hover:bg-primary/90"
              >
                Build my resume
                <ArrowRight size={16} />
              </Link>
              <Link
                to={user ? "/jobs" : "/signup"}
                className="inline-flex items-center justify-center gap-2 rounded-full border border-border bg-card px-7 py-4 text-sm font-bold transition hover:border-primary/40 hover:bg-surface"
              >
                <BriefcaseBusiness size={16} />
                See job matches
              </Link>
            </div>

            <div className="mt-8 flex flex-wrap items-center gap-x-6 gap-y-3 text-[11px] font-semibold text-muted-foreground">
              <span className="inline-flex items-center gap-1.5">
                <ShieldCheck size={14} className="text-primary" />
                ATS-safe formatting
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Check size={14} className="text-primary" />
                Free to start
              </span>
              <span className="inline-flex items-center gap-1.5">
                <Target size={14} className="text-primary" />
                First draft in minutes
              </span>
            </div>

            <div className="mt-10 flex items-center gap-4 border-t border-border/70 pt-6">
              <div className="flex -space-x-2">
                {["MT", "PS", "LK", "JR"].map((initials, index) => (
                  <span
                    key={initials}
                    className={`grid h-8 w-8 place-items-center rounded-full border-2 border-background text-[9px] font-extrabold ${
                      index % 2 === 0
                        ? "bg-primary text-primary-foreground"
                        : "bg-accent text-accent-foreground"
                    }`}
                  >
                    {initials}
                  </span>
                ))}
              </div>
              <div>
                <div className="flex items-center gap-0.5 text-primary">
                  {Array.from({ length: 5 }).map((_, index) => (
                    <Star key={index} size={12} fill="currentColor" />
                  ))}
                </div>
                <p className="mt-1 text-[11px] text-muted-foreground">
                  Built for people who would rather apply than tweak margins.
                </p>
              </div>
            </div>
          </div>

          <div className="relative animate-rise-slow lg:pl-4">
            <HeroPreview />
          </div>
        </div>
      </section>

      {/* ------------------------------------------------------------- Logos */}
      <section className="border-y border-border bg-surface/40 py-7">
        <div className="container-page">
          <p className="text-center text-[10px] font-bold uppercase tracking-[0.22em] text-muted-foreground">
            RAI users are landing roles at teams like
          </p>
          <div className="relative mt-5 overflow-hidden [mask-image:linear-gradient(to_right,transparent,black_12%,black_88%,transparent)]">
            <div className="flex w-max animate-marquee items-center gap-12 pr-12 text-lg font-extrabold tracking-tight text-foreground/35 sm:text-xl">
              {[...COMPANIES, ...COMPANIES].map((company, index) => (
                <span key={`${company}-${index}`} className="whitespace-nowrap">
                  {company}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* ------------------------------------------------------------ Problem */}
      <section className="container-page py-20 lg:py-28">
        <Reveal>
          <div className="relative overflow-hidden rounded-4xl bg-primary px-6 py-12 text-primary-foreground sm:px-10 lg:px-14 lg:py-16">
            <div className="absolute inset-0 dot-grid opacity-10" />
            <div className="absolute -right-24 -top-24 h-72 w-72 rounded-full bg-accent/20 blur-3xl" />

            <div className="relative grid items-center gap-12 lg:grid-cols-[1.05fr_0.95fr]">
              <div>
                <p className="eyebrow text-primary-foreground/60">
                  <span className="h-1 w-6 rounded-full bg-accent" />
                  The real problem
                </p>
                <h2 className="mt-4 text-balance text-4xl font-extrabold leading-[1.05] sm:text-5xl">
                  Most resumes aren't rejected.
                  <br />
                  They're{" "}
                  <em className="font-display font-normal italic text-accent">
                    filtered out.
                  </em>
                </h2>
                <p className="mt-5 max-w-lg text-sm leading-relaxed text-primary-foreground/70">
                  Before a recruiter ever sees your name, software is checking
                  structure, dates and keywords. One stray table or a missing skill
                  can end the application silently.
                </p>

                <div className="mt-8 grid grid-cols-3 gap-4 border-t border-white/15 pt-6">
                  <div>
                    <p className="text-2xl font-extrabold text-accent">75%</p>
                    <p className="mt-1 text-[10px] leading-snug text-primary-foreground/60">
                      of resumes are read by an ATS first
                    </p>
                  </div>
                  <div>
                    <p className="text-2xl font-extrabold text-accent">6s</p>
                    <p className="mt-1 text-[10px] leading-snug text-primary-foreground/60">
                      average human scan time
                    </p>
                  </div>
                  <div>
                    <p className="text-2xl font-extrabold text-accent">1</p>
                    <p className="mt-1 text-[10px] leading-snug text-primary-foreground/60">
                      page to make it count
                    </p>
                  </div>
                </div>
              </div>

              <div className="rounded-3xl border border-white/15 bg-white/10 p-5 backdrop-blur">
                <div className="flex items-center justify-between">
                  <p className="text-[10px] font-bold uppercase tracking-[0.18em] text-primary-foreground/60">
                    ATS preview
                  </p>
                  <span className="inline-flex items-center gap-1.5 rounded-full bg-accent/15 px-2 py-1 text-[9px] font-bold text-accent">
                    <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-accent" />
                    Scanning
                  </span>
                </div>

                <div className="mt-4 space-y-2.5">
                  {[
                    { label: "Contact information", state: "Parsed", ok: true },
                    { label: "Work experience", state: "3 roles found", ok: true },
                    { label: "Skills section", state: "Parsed as body text", ok: false },
                    { label: "Job keywords", state: "47% matched", ok: false },
                  ].map((row) => (
                    <div
                      key={row.label}
                      className="flex items-center justify-between rounded-2xl border border-white/10 bg-primary-foreground/5 px-3.5 py-3"
                    >
                      <span className="text-[11px] font-semibold">{row.label}</span>
                      <span
                        className={`inline-flex items-center gap-1 text-[9px] font-bold ${
                          row.ok ? "text-accent" : "text-amber-300"
                        }`}
                      >
                        {row.ok ? <Check size={11} /> : <CircleDashed size={11} />}
                        {row.state}
                      </span>
                    </div>
                  ))}
                </div>

                <div className="mt-4 rounded-2xl bg-white/10 p-4">
                  <div className="flex items-center justify-between text-[10px] font-bold uppercase tracking-[0.14em] text-primary-foreground/60">
                    <span>Keyword coverage</span>
                    <span className="text-accent">47%</span>
                  </div>
                  <div className="mt-2 h-2 overflow-hidden rounded-full bg-white/10">
                    <div className="h-full w-[47%] rounded-full bg-accent" />
                  </div>
                  <div className="mt-3 flex flex-wrap gap-1.5">
                    {["SQL", "Agile", "Roadmap", "SaaS"].map((tag) => (
                      <span
                        key={tag}
                        className="rounded-full border border-white/15 px-2 py-0.5 text-[9px] text-primary-foreground/70"
                      >
                        {tag}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </Reveal>
      </section>

      {/* ----------------------------------------------------------- Features */}
      <section id="features" className="container-page scroll-mt-24 pb-20 lg:pb-28">
        <Reveal>
          <SectionIntro
            eyebrow="What RAI does"
            title="Everything between"
            emphasis="“good” and “hired.”"
            body="Four tools that work together: write, score, target and apply. No tab-hopping, no generic ChatGPT prompts."
            align="center"
          />
        </Reveal>

        <div className="mt-12 grid gap-4 md:grid-cols-2">
          {FEATURES.map((feature, index) => (
            <Reveal key={feature.title} delay={index * 80}>
              <article className="group flex h-full flex-col justify-between rounded-3xl border border-border bg-card p-7 transition duration-300 hover:-translate-y-1 hover:border-primary/30 hover:shadow-soft sm:p-8">
                <div>
                  <span
                    className={`grid h-12 w-12 place-items-center rounded-2xl ${feature.tone}`}
                  >
                    <feature.icon size={20} />
                  </span>
                  <h3 className="mt-6 text-2xl font-extrabold tracking-tight">
                    {feature.title}
                  </h3>
                  <p className="mt-3 max-w-md text-sm leading-relaxed text-muted-foreground">
                    {feature.body}
                  </p>
                </div>

                <div className="mt-8 flex items-center gap-2 text-[11px] font-bold text-primary opacity-0 transition group-hover:opacity-100">
                  Included in every resume
                  <ArrowRight size={13} />
                </div>
              </article>
            </Reveal>
          ))}
        </div>
      </section>

      {/* ---------------------------------------------------------------- ATS */}
      <section id="ats" className="scroll-mt-24 border-y border-border bg-surface/40 py-20 lg:py-28">
        <div className="container-page grid items-center gap-14 lg:grid-cols-2">
          <Reveal>
            <SectionIntro
              eyebrow="ATS score"
              title="Stop applying"
              emphasis="blind."
              body="Paste the job description and see your resume the way the software sees it. Then close the gap in the editor — not in a spreadsheet."
            />

            <ul className="mt-8 space-y-4">
              {[
                {
                  title: "A score you can act on",
                  body: "Content, format and keyword coverage broken into sections, not one vague number.",
                },
                {
                  title: "Matched and missing keywords",
                  body: "Know which skills already landed and which ones are quietly costing you the interview.",
                },
                {
                  title: "Rewrites grounded in your facts",
                  body: "Accept a stronger bullet without inventing experience you don't have.",
                },
              ].map((item) => (
                <li key={item.title} className="flex gap-3">
                  <span className="mt-0.5 grid h-5 w-5 shrink-0 place-items-center rounded-full bg-primary text-primary-foreground">
                    <Check size={12} strokeWidth={3} />
                  </span>
                  <div>
                    <p className="text-sm font-bold">{item.title}</p>
                    <p className="mt-1 text-[13px] leading-relaxed text-muted-foreground">
                      {item.body}
                    </p>
                  </div>
                </li>
              ))}
            </ul>

            <Link
              to={primaryTo}
              className="mt-8 inline-flex items-center gap-2 rounded-full bg-primary px-6 py-3.5 text-sm font-bold text-primary-foreground transition hover:-translate-y-0.5 hover:bg-primary/90"
            >
              Score my resume
              <ArrowRight size={15} />
            </Link>
          </Reveal>

          <Reveal delay={120}>
            <div className="relative mx-auto max-w-md rounded-4xl border border-border bg-card p-6 shadow-soft sm:p-8">
              <div className="flex items-center justify-between">
                <div>
                  <p className="eyebrow">Resume check</p>
                  <h3 className="mt-2 text-xl font-extrabold">Backend Engineer</h3>
                  <p className="mt-1 text-[11px] text-muted-foreground">
                    Cobalt Systems · Remote
                  </p>
                </div>
                <span className="rounded-full bg-accent px-2.5 py-1 text-[10px] font-extrabold text-accent-foreground">
                  Target
                </span>
              </div>

              <div className="mt-6 flex items-center gap-6 rounded-3xl bg-surface/70 p-5">
                <ScoreRing value={82} size={104} stroke={9} label="Score" />
                <div>
                  <p className="text-sm font-extrabold">Good, not yet great</p>
                  <p className="mt-1 text-[11px] leading-relaxed text-muted-foreground">
                    You're close. Three keywords and one metric would push this
                    into the top band.
                  </p>
                </div>
              </div>

              <div className="mt-5 space-y-3">
                {[
                  { label: "Content", value: 90 },
                  { label: "Format", value: 96 },
                  { label: "Keywords", value: 68 },
                ].map((row) => (
                  <div key={row.label}>
                    <div className="flex items-center justify-between text-[11px] font-bold">
                      <span>{row.label}</span>
                      <span className="text-muted-foreground">{row.value}</span>
                    </div>
                    <div className="mt-1.5 h-1.5 overflow-hidden rounded-full bg-surface">
                      <div
                        className={`h-full rounded-full ${
                          row.value > 80 ? "bg-primary" : "bg-accent"
                        }`}
                        style={{ width: `${row.value}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              <div className="mt-5 rounded-2xl border border-border bg-surface/50 p-4">
                <p className="text-[10px] font-bold uppercase tracking-[0.16em] text-muted-foreground">
                  Missing keywords
                </p>
                <div className="mt-2 flex flex-wrap gap-1.5">
                  {["Kubernetes", "GraphQL", "Observability"].map((tag) => (
                    <span
                      key={tag}
                      className="rounded-full border border-border bg-card px-2 py-0.5 text-[10px] font-semibold"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          </Reveal>
        </div>
      </section>

      {/* --------------------------------------------------------------- Jobs */}
      <section id="jobs" className="container-page scroll-mt-24 py-20 lg:py-28">
        <Reveal>
          <div className="flex flex-col justify-between gap-6 sm:flex-row sm:items-end">
            <SectionIntro
              eyebrow="Job matching"
              title="Roles that fit"
              emphasis="your resume."
              body="Live listings, ranked by the skills you actually have. See the match score before you spend an hour tailoring."
            />
            <Link
              to={user ? "/jobs" : "/signup"}
              className="inline-flex shrink-0 items-center gap-2 rounded-full border border-border bg-card px-5 py-3 text-sm font-bold transition hover:border-primary/40"
            >
              See my matches
              <ArrowUpRight size={15} />
            </Link>
          </div>
        </Reveal>

        <div className="mt-10 grid gap-4 md:grid-cols-3">
          {SAMPLE_JOBS.map((job, index) => (
            <Reveal key={job.id} delay={index * 80}>
              <JobCard job={job} />
            </Reveal>
          ))}
        </div>

        <p className="mt-5 text-center text-[11px] text-muted-foreground">
          Live roles from Remotive and Arbeitnow, ranked against your resume. A
          curated set appears if a provider is unavailable.
        </p>
      </section>

      {/* ----------------------------------------------------------- How it works */}
      <section className="border-y border-border bg-surface/40 py-20 lg:py-28">
        <div className="container-page">
          <Reveal>
            <SectionIntro
              eyebrow="How it works"
              title="From messy draft to"
              emphasis="confident apply."
              body="Three steps, one workspace. RAI keeps the boring parts quiet."
              align="center"
            />
          </Reveal>

          <div className="mt-12 grid gap-4 lg:grid-cols-3">
            {STEPS.map((step, index) => (
              <Reveal key={step.number} delay={index * 100}>
                <div className="relative h-full rounded-3xl border border-border bg-card p-7">
                  <span className="font-display text-5xl text-primary/20">
                    {step.number}
                  </span>
                  <h3 className="mt-3 text-xl font-extrabold">{step.title}</h3>
                  <p className="mt-2 text-[13px] leading-relaxed text-muted-foreground">
                    {step.body}
                  </p>
                  {index < STEPS.length - 1 && (
                    <ArrowRight
                      size={18}
                      className="absolute -right-3 top-9 hidden text-border lg:block"
                    />
                  )}
                </div>
              </Reveal>
            ))}
          </div>
        </div>
      </section>

      {/* ---------------------------------------------------------- Templates */}
      <section id="templates" className="container-page scroll-mt-24 py-20 lg:py-28">
        <Reveal>
          <SectionIntro
            eyebrow="Templates"
            title="Formats that look good"
            emphasis="and parse cleanly."
            body="Every template is single-column, real text and recruiter-tested. Switch the look without breaking the structure."
            align="center"
          />
        </Reveal>

        <div className="mt-12 grid gap-5 md:grid-cols-3">
          {[
            { name: "Classic", tone: "border-t-primary", accent: "bg-primary" },
            { name: "Modern", tone: "border-t-accent", accent: "bg-accent" },
            { name: "Minimal", tone: "border-t-foreground", accent: "bg-foreground" },
          ].map((template, index) => (
            <Reveal key={template.name} delay={index * 90}>
              <div className="group overflow-hidden rounded-3xl border border-border bg-card transition duration-300 hover:-translate-y-1 hover:shadow-soft">
                <div className={`border-t-4 ${template.tone} bg-surface/40 p-6`}>
                  <div className="mx-auto aspect-[3/4] max-w-[220px] rounded-sm bg-white p-4 shadow-md transition group-hover:-rotate-1">
                    <div className="flex items-center justify-between">
                      <div className="h-2 w-20 rounded-full bg-neutral-800" />
                      <div className={`h-4 w-4 rounded-full ${template.accent}`} />
                    </div>
                    <div className="mt-3 h-1 w-24 rounded-full bg-neutral-300" />
                    <div className="mt-1.5 h-1 w-16 rounded-full bg-neutral-200" />

                    <div className="mt-5 space-y-2">
                      <div className="h-1 w-12 rounded-full bg-neutral-800" />
                      <div className="h-1 w-full rounded-full bg-neutral-200" />
                      <div className="h-1 w-[90%] rounded-full bg-neutral-200" />
                      <div className="h-1 w-[76%] rounded-full bg-neutral-200" />
                    </div>

                    <div className="mt-4 space-y-2">
                      <div className="h-1 w-14 rounded-full bg-neutral-800" />
                      <div className="flex justify-between">
                        <div className="h-1 w-20 rounded-full bg-neutral-300" />
                        <div className="h-1 w-8 rounded-full bg-neutral-200" />
                      </div>
                      <div className="h-1 w-full rounded-full bg-neutral-200" />
                      <div className="h-1 w-[84%] rounded-full bg-neutral-200" />
                    </div>

                    <div className="mt-4 space-y-2">
                      <div className="h-1 w-10 rounded-full bg-neutral-800" />
                      <div className="flex flex-wrap gap-1">
                        {[10, 14, 8, 12, 9].map((width, i) => (
                          <div
                            key={i}
                            className="h-2 rounded-full bg-neutral-200"
                            style={{ width: `${width * 3}px` }}
                          />
                        ))}
                      </div>
                    </div>
                  </div>
                </div>

                <div className="flex items-center justify-between p-5">
                  <div>
                    <p className="text-sm font-extrabold">{template.name}</p>
                    <p className="mt-0.5 text-[11px] text-muted-foreground">
                      ATS-safe · single column
                    </p>
                  </div>
                  <Link
                    to={primaryTo}
                    className="grid h-9 w-9 place-items-center rounded-full border border-border transition hover:bg-primary hover:text-primary-foreground"
                    aria-label={`Use the ${template.name} template`}
                  >
                    <ArrowUpRight size={15} />
                  </Link>
                </div>
              </div>
            </Reveal>
          ))}
        </div>
      </section>

      {/* --------------------------------------------------------- Testimonials */}
      <section className="container-page pb-20 lg:pb-28">
        <Reveal>
          <SectionIntro
            eyebrow="Early feedback"
            title="Less noise,"
            emphasis="better applications."
            align="center"
          />
        </Reveal>

        <div className="mt-10 grid gap-4 md:grid-cols-3">
          {TESTIMONIALS.map((item, index) => (
            <Reveal key={item.name} delay={index * 90}>
              <figure className="flex h-full flex-col justify-between rounded-3xl border border-border bg-card p-6">
                <div>
                  <div className="flex items-center gap-0.5 text-primary">
                    {Array.from({ length: 5 }).map((_, star) => (
                      <Star key={star} size={12} fill="currentColor" />
                    ))}
                  </div>
                  <blockquote className="mt-4 text-[14px] leading-relaxed text-foreground/85">
                    “{item.quote}”
                  </blockquote>
                </div>
                <figcaption className="mt-6 flex items-center gap-3 border-t border-border pt-4">
                  <span className="grid h-9 w-9 place-items-center rounded-full bg-primary/10 text-[11px] font-extrabold text-primary">
                    {item.initials}
                  </span>
                  <div>
                    <p className="text-xs font-bold">{item.name}</p>
                    <p className="text-[10px] text-muted-foreground">{item.role}</p>
                  </div>
                </figcaption>
              </figure>
            </Reveal>
          ))}
        </div>
      </section>

      {/* ---------------------------------------------------------------- FAQ */}
      <section id="faq" className="scroll-mt-24 border-t border-border bg-surface/40 py-20 lg:py-28">
        <div className="container-page grid gap-12 lg:grid-cols-[0.85fr_1.15fr]">
          <Reveal>
            <SectionIntro
              eyebrow="FAQ"
              title="Questions,"
              emphasis="answered."
              body="Everything you might want to know before trusting a robot with your resume."
            />
          </Reveal>

          <Reveal delay={100}>
            <div className="divide-y divide-border rounded-3xl border border-border bg-card">
              {FAQS.map((faq) => (
                <details key={faq.q} className="group px-6 py-5">
                  <summary className="flex cursor-pointer list-none items-center justify-between gap-4 text-sm font-bold">
                    {faq.q}
                    <span className="grid h-6 w-6 shrink-0 place-items-center rounded-full border border-border text-muted-foreground transition group-open:rotate-45 group-open:border-primary group-open:text-primary">
                      +
                    </span>
                  </summary>
                  <p className="mt-3 pr-8 text-[13px] leading-relaxed text-muted-foreground">
                    {faq.a}
                  </p>
                </details>
              ))}
            </div>
          </Reveal>
        </div>
      </section>

      {/* ------------------------------------------------------------ Final CTA */}
      <section className="container-page py-20 lg:py-28">
        <Reveal>
          <div className="relative overflow-hidden rounded-4xl bg-foreground px-6 py-14 text-background sm:px-12 lg:px-16 lg:py-20">
            <div className="absolute inset-0 dot-grid opacity-10" />
            <div className="absolute -left-20 top-0 h-64 w-64 rounded-full bg-primary/40 blur-3xl" />
            <div className="absolute -right-16 bottom-0 h-64 w-64 rounded-full bg-accent/25 blur-3xl" />

            <div className="relative mx-auto max-w-3xl text-center">
              <Pill className="border-white/15 bg-white/10 text-background">
                <Sparkles size={12} />
                Your next role is already out there
              </Pill>
              <h2 className="mt-6 text-balance text-4xl font-extrabold leading-[1.02] sm:text-6xl">
                Go get it with a resume that{" "}
                <em className="font-display font-normal italic text-accent">
                  does the talking.
                </em>
              </h2>
              <p className="mx-auto mt-5 max-w-xl text-sm leading-relaxed text-background/60">
                Build, score and tailor in one place. Start free — no credit card,
                no dark patterns, no “pro” wall in front of the basics.
              </p>

              <div className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row">
                <Link
                  to={primaryTo}
                  className="inline-flex items-center gap-2 rounded-full bg-accent px-7 py-4 text-sm font-bold text-accent-foreground transition hover:-translate-y-0.5"
                >
                  {user ? "Open my dashboard" : "Start building free"}
                  <ArrowRight size={16} />
                </Link>
                <Link
                  to={user ? "/jobs" : "/signup"}
                  className="inline-flex items-center gap-2 rounded-full border border-white/20 px-7 py-4 text-sm font-bold text-background transition hover:bg-white/10"
                >
                  Browse job matches
                  <BriefcaseBusiness size={16} />
                </Link>
              </div>

              <p className="mt-6 text-[11px] text-background/40">
                Your data stays yours. Public sharing is opt-in.
              </p>
            </div>
          </div>
        </Reveal>
      </section>
    </div>
  );
}
