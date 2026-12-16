import { X } from "lucide-react";

export default function PointsList({ points, itemIndex, updatePoint, removePoint, addPoint }) {
  return (
    <div className="space-y-2">
      {(points || []).map((point, idx) => (
        <div key={idx} className="flex items-center gap-1">
          <input
            className="field"
            placeholder={`Bullet ${idx + 1}`}
            value={point || ""}
            onChange={(e) => updatePoint(itemIndex, idx, e.target.value)}
          />
          <button
            type="button"
            onClick={() => removePoint(itemIndex, idx)}
            className="grid h-8 w-8 shrink-0 place-items-center rounded-lg text-muted-foreground transition hover:bg-red-500/10 hover:text-red-500"
            aria-label={`Remove bullet ${idx + 1}`}
          >
            <X size={14} />
          </button>
        </div>
      ))}
      <button
        type="button"
        className="text-[11px] font-bold text-primary transition hover:text-primary/80"
        onClick={() => addPoint(itemIndex)}
      >
        + Add bullet
      </button>
    </div>
  );
}
