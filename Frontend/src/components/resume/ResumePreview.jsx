import { Loader2 } from "lucide-react";

import { usePreviewHtml } from "../../hooks/usePreviewHtml";
import {
  DEFAULT_ACCENT,
  DEFAULT_DENSITY,
  DEFAULT_TEMPLATE,
} from "./designOptions";
import ResumePage from "./ResumePage";

/**
 * Live render of the resume being edited. Design choices live in the
 * "Continue & export" dialog, so this pane only follows the draft.
 */
export default function ResumePreview({ data }) {
  const template = data?.template || DEFAULT_TEMPLATE;
  const density = data?.density || DEFAULT_DENSITY;
  const accent = data?.accent || DEFAULT_ACCENT;
  const { html, failed } = usePreviewHtml({ template, density, accent, resume: data });

  return (
    <div className="mx-auto w-full max-w-[820px] overflow-hidden rounded-xl border border-border bg-white shadow-soft">
      {failed ? (
        <p className="p-6 text-xs text-muted-foreground">
          Preview is unavailable right now. Your edits are still saved.
        </p>
      ) : html ? (
        <ResumePage html={html} title="Live resume preview" />
      ) : (
        <div className="flex aspect-[210/297] flex-col items-center justify-center gap-2 text-xs text-muted-foreground">
          <Loader2 size={16} className="animate-spin" />
          Rendering preview…
        </div>
      )}
    </div>
  );
}
