import { Link } from "react-router-dom";
import { Sparkles } from "lucide-react";

export default function BrandMark({ to = "/", compact = false, className = "" }) {
  return (
    <Link
      to={to}
      className={`group inline-flex items-center gap-2.5 ${className}`}
      aria-label="RAI — Resume Builder AI"
    >
      <span className="relative grid h-9 w-9 place-items-center rounded-xl bg-primary text-primary-foreground shadow-sm transition-transform duration-300 group-hover:-rotate-6">
        <Sparkles size={17} strokeWidth={2.4} />
        <span className="absolute -right-0.5 -top-0.5 h-2 w-2 rounded-full bg-accent ring-2 ring-background" />
      </span>
      <span className="leading-none">
        <span className="block text-[17px] font-extrabold tracking-[0.22em]">
          RAI
        </span>
        {!compact && (
          <span className="mt-1 block text-[9px] font-semibold uppercase tracking-[0.18em] text-muted-foreground">
            Resume Builder AI
          </span>
        )}
      </span>
    </Link>
  );
}
