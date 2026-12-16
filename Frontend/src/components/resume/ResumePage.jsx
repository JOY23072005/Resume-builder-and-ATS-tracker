import { useEffect, useRef, useState } from "react";

// A4 at 96 dpi. The backend renders HTML sized in millimetres, so the frame is
// laid out at this width and scaled down to fit its container.
const PAGE_WIDTH = 794;
const PAGE_HEIGHT = 1123;

const BLANK_PAGE =
  '<!DOCTYPE html><html><head><style>html,body{margin:0;background:#fff}</style></head><body></body></html>';

/**
 * A paginated preview of already-rendered resume HTML.
 *
 * `frameHeight` crops the page to a thumbnail; without it the frame grows to
 * the full document height so multi-page resumes stay readable.
 */
export default function ResumePage({
  html,
  title = "Resume preview",
  frameHeight,
  className = "",
}) {
  const wrapRef = useRef(null);
  const frameRef = useRef(null);
  const [width, setWidth] = useState(0);
  const [contentHeight, setContentHeight] = useState(PAGE_HEIGHT);

  useEffect(() => {
    const wrap = wrapRef.current;
    if (!wrap) return undefined;

    const sync = () => setWidth(wrap.clientWidth);
    sync();

    if (typeof ResizeObserver === "undefined") {
      window.addEventListener("resize", sync);
      return () => window.removeEventListener("resize", sync);
    }

    const observer = new ResizeObserver(sync);
    observer.observe(wrap);
    return () => observer.disconnect();
  }, []);

  const cropped = Boolean(frameHeight);
  const scale = width ? Math.min(width / PAGE_WIDTH, 1) : 0;
  const height = cropped ? frameHeight : Math.max(Math.round(contentHeight * scale), 1);

  const measureDocument = () => {
    if (cropped || !frameRef.current) return;
    const body = frameRef.current.contentDocument?.body;
    if (!body) return;

    // The sheet sets `min-height: 297mm`, so this is never below one page.
    const measured = Math.ceil(body.getBoundingClientRect().height);
    if (measured > 0) {
      setContentHeight((previous) => (Math.abs(previous - measured) > 1 ? measured : previous));
    }
  };

  return (
    <div
      ref={wrapRef}
      className={`relative overflow-hidden bg-white ${className}`}
      style={{ height }}
    >
      {scale > 0 && (
        <iframe
          ref={frameRef}
          title={title}
          srcDoc={html || BLANK_PAGE}
          sandbox="allow-same-origin"
          scrolling="no"
          tabIndex={-1}
          onLoad={measureDocument}
          style={{
            display: "block",
            width: PAGE_WIDTH,
            height: cropped ? frameHeight / scale : contentHeight,
            border: 0,
            background: "#ffffff",
            transform: `scale(${scale})`,
            transformOrigin: "top left",
          }}
        />
      )}
    </div>
  );
}
