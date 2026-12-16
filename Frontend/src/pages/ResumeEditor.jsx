import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import {
  ArrowLeft,
  Check,
  CloudOff,
  Download,
  Loader2,
  Sparkles,
} from "lucide-react";

import { getResumeById, updateResume, exportToPdf } from "../services/resume.service";
import ResumeSidebar from "../components/resume/ResumeSidebar";
import AiStudio from "../components/resume/AiStudio";

import BasicsSection from "../components/resume/sections/BasicsSection";
import EducationSection from "../components/resume/sections/EducationSection";
import ExperienceSection from "../components/resume/sections/ExperienceSection";
import ProjectSection from "../components/resume/sections/ProjectSection";
import SkillSection from "../components/resume/sections/SkillSection";
import AchievementsSection from "../components/resume/sections/AchievementsSection";

import ResumePreview from "../components/resume/ResumePreview";
import DesignExportModal from "../components/resume/DesignExportModal";
import { DEFAULT_DENSITY, DEFAULT_TEMPLATE } from "../components/resume/designOptions";
import LoadingScreen from "../components/layout/LoadingScreen";
import { useLoading } from "../context/LoadingContext";

function SaveStatus({ status }) {
  if (status === "saving") {
    return (
      <span className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-muted-foreground">
        <Loader2 size={12} className="animate-spin" />
        Saving…
      </span>
    );
  }
  if (status === "error") {
    return (
      <span className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-red-500">
        <CloudOff size={12} />
        Not saved
      </span>
    );
  }
  if (status === "saved") {
    return (
      <span className="inline-flex items-center gap-1.5 text-[11px] font-semibold text-primary">
        <Check size={12} />
        Saved
      </span>
    );
  }
  return (
    <span className="text-[11px] font-semibold text-muted-foreground">
      Autosave on
    </span>
  );
}

export default function ResumeEditor() {
  const { id } = useParams();
  const { startLoading, stopLoading } = useLoading();

  const [resumeData, setResumeData] = useState(null);
  const [status, setStatus] = useState("idle");
  const [activeSection, setActiveSection] = useState("basics");
  const [designOpen, setDesignOpen] = useState(false);
  const firstLoad = useRef(true);

  useEffect(() => {
    let active = true;
    getResumeById(id)
      .then((res) => {
        if (active) setResumeData(res?.data?.resume ?? null);
      })
      .catch(() => {
        if (active) setStatus("error");
      });
    return () => {
      active = false;
    };
  }, [id]);

  useEffect(() => {
    if (!resumeData) return undefined;

    if (firstLoad.current) {
      firstLoad.current = false;
      return undefined;
    }

    setStatus("saving");
    const timer = setTimeout(async () => {
      try {
        await updateResume(id, resumeData);
        setStatus("saved");
      } catch {
        setStatus("error");
      }
    }, 1200);

    return () => clearTimeout(timer);
  }, [resumeData, id]);

  const handleExport = useCallback(async () => {
    startLoading("Generating PDF…");
    try {
      await exportToPdf(id, `${resumeData?.title || "resume"}.pdf`);
      return true;
    } catch {
      // exportToPdf surfaces its own toast.
      return false;
    } finally {
      stopLoading();
    }
  }, [id, resumeData?.title, startLoading, stopLoading]);

  // Saving first is what makes the downloaded PDF match the preview: the export
  // endpoint renders from the stored template, density and accent.
  const handleDesignExport = useCallback(
    async ({ template, density, accent }) => {
      if (!resumeData) return false;

      const next = { ...resumeData, template, density, accent };
      setResumeData(next);
      setStatus("saving");

      try {
        await updateResume(id, next);
        setStatus("saved");
      } catch {
        setStatus("error");
        return false;
      }

      return handleExport();
    },
    [id, resumeData, handleExport]
  );


  const handleSave = useCallback(async () => {
    if (!resumeData) return;
    setStatus("saving");
    try {
      await updateResume(id, resumeData);
      setStatus("saved");
    } catch {
      setStatus("error");
    }
  }, [id, resumeData]);

  if (!resumeData) {
    return <LoadingScreen label="Opening your resume" />;
  }

  return (
    <div className="border-b border-border bg-surface/30">
      <div className="container-page flex flex-wrap items-center justify-between gap-3 py-3">
        <div className="flex min-w-0 items-center gap-3">
          <Link
            to="/dashboard"
            className="grid h-9 w-9 shrink-0 place-items-center rounded-full border border-border bg-card text-muted-foreground transition hover:text-foreground"
            aria-label="Back to dashboard"
          >
            <ArrowLeft size={15} />
          </Link>
          <div className="min-w-0">
            <h1 className="truncate text-sm font-extrabold">{resumeData.title}</h1>
            <div className="mt-0.5 flex items-center gap-3">
              <SaveStatus status={status} />
              <span className="h-1 w-1 rounded-full bg-border" />
              <span className="text-[11px] text-muted-foreground">
                {resumeData.template || "classic"} template
              </span>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={handleSave}
            className="hidden rounded-full border border-border bg-card px-4 py-2 text-xs font-bold transition hover:border-primary/40 sm:inline-flex"
          >
            Save now
          </button>
          <button
            type="button"
            onClick={() => setDesignOpen(true)}
            className="inline-flex items-center gap-2 rounded-full bg-primary px-4 py-2.5 text-xs font-bold text-primary-foreground shadow-sm shadow-primary/20 transition hover:bg-primary/90"
          >
            <Download size={13} />
            Continue &amp; export
          </button>
        </div>
      </div>

      <div className="container-page grid gap-5 pb-16 pt-6 lg:grid-cols-[210px_minmax(0,1fr)_minmax(0,1.05fr)]">
        <aside className="lg:sticky lg:top-[92px] lg:self-start">
          <div className="flex items-center gap-2 px-1 pb-3">
            <Sparkles size={13} className="text-primary" />
            <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-muted-foreground">
              Sections
            </span>
          </div>
          <ResumeSidebar
            activeSection={activeSection}
            setActiveSection={setActiveSection}
            resumeData={resumeData}
            setResumeData={setResumeData}
          />
        </aside>

        <div className="min-w-0 space-y-5">
          <div className="rounded-3xl border border-border bg-card p-5">
            {activeSection === "basics" && (
              <BasicsSection resumeData={resumeData} setResumeData={setResumeData} />
            )}
            {activeSection === "education" && (
              <EducationSection resumeData={resumeData} setResumeData={setResumeData} />
            )}
            {activeSection === "experience" && (
              <ExperienceSection resumeData={resumeData} setResumeData={setResumeData} />
            )}
            {activeSection === "projects" && (
              <ProjectSection resumeData={resumeData} setResumeData={setResumeData} />
            )}
            {activeSection === "skills" && (
              <SkillSection resumeData={resumeData} setResumeData={setResumeData} />
            )}
            {activeSection === "achievements" && (
              <AchievementsSection
                resumeData={resumeData}
                setResumeData={setResumeData}
              />
            )}
          </div>

          <AiStudio
            resumeId={id}
            resumeData={resumeData}
            setResumeData={setResumeData}
          />
        </div>

        <div className="min-w-0 lg:sticky lg:top-[92px] lg:self-start">
          <div className="mb-3 flex items-center justify-between px-1">
            <span className="text-[10px] font-bold uppercase tracking-[0.16em] text-muted-foreground">
              Live preview
            </span>
            <span className="text-[10px] text-muted-foreground">
              {resumeData.template || DEFAULT_TEMPLATE} ·{" "}
              {resumeData.density || DEFAULT_DENSITY}
            </span>
          </div>
          <div className="max-h-[calc(100vh-140px)] overflow-auto rounded-3xl border border-border bg-surface/60 p-3">
            <ResumePreview data={resumeData} />
          </div>
        </div>
      </div>

      {designOpen && (
        <DesignExportModal
          onClose={() => setDesignOpen(false)}
          resumeData={resumeData}
          onExport={handleDesignExport}
        />
      )}
    </div>
  );
}
