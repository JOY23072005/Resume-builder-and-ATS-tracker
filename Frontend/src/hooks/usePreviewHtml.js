import { useEffect, useState } from "react";

import { renderResumePreview } from "../services/resume.service";

// Sample renders are design-only, so one request per template/density pair
// serves every thumbnail and the design dialog's preview pane.
const cache = new Map();
const pending = new Map();

// Keeps the live editor preview from firing a render on every keystroke.
const LIVE_DEBOUNCE_MS = 250;

function loadSpecimen(template, density) {
  const key = `${template}|${density}`;
  const cached = cache.get(key);
  if (cached) return Promise.resolve(cached);

  const inFlight = pending.get(key);
  if (inFlight) return inFlight;

  const request = renderResumePreview({ template, density })
    .then((html) => {
      cache.set(key, html);
      return html;
    })
    .finally(() => pending.delete(key));

  pending.set(key, request);
  return request;
}

/**
 * Preview HTML for one design.
 *
 * Pass `resume` to preview the draft being edited (the editor pane). Leave it
 * out to preview the fixed sample resume the design dialog compares designs on.
 */
export function usePreviewHtml({ template, density, resume } = {}) {
  const live = resume !== undefined;
  const key = `${live ? "live" : "sample"}|${template}|${density}`;
  const [preview, setPreview] = useState({ key: "", html: "", failed: false });

  useEffect(() => {
    let active = true;

    const run = () => {
      const request = live
        ? renderResumePreview({ template, density, resume })
        : loadSpecimen(template, density);

      request
        .then((html) => {
          if (active) setPreview({ key, html, failed: false });
        })
        .catch(() => {
          if (active) setPreview({ key, html: "", failed: true });
        });
    };

    if (!live) {
      run();
      return () => {
        active = false;
      };
    }

    const timer = setTimeout(run, LIVE_DEBOUNCE_MS);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [live, template, density, resume, key]);

  // A render for a different design must never be shown as the current one.
  const current = preview.key === key;
  return {
    html: current ? preview.html : "",
    failed: current && preview.failed,
  };
}
