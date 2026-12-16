import { useSortable } from "@dnd-kit/react/sortable";
import { GripVertical } from "lucide-react";

export default function SortableCardShell({ id, index, label, className = "", children }) {
  const { ref, handleRef, isDragging } = useSortable({ id, index });

  return (
    <div
      ref={ref}
      style={{ zIndex: isDragging ? 10 : 1 }}
      className={`entry-card ${className} ${isDragging ? "opacity-60 shadow-xl" : ""}`}
    >
      <div className="entry-card-header">
        <div
          ref={handleRef}
          className="cursor-grab p-1 text-muted-foreground transition-colors hover:text-foreground active:cursor-grabbing"
        >
          <GripVertical size={15} />
        </div>
        <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
          {label}
        </span>
      </div>
      {children}
    </div>
  );
}
