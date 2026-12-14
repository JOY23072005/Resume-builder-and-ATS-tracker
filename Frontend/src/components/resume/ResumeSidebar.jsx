import { DragDropProvider } from "@dnd-kit/react";
import { useSortable, isSortable } from "@dnd-kit/react/sortable";
import { GripVertical, Eye, EyeOff } from "lucide-react";

const DEFAULT_ORDER = [
  { id: "experience", visible: true },
  { id: "projects", visible: true },
  { id: "education", visible: true },
  { id: "skills", visible: true },
  { id: "achievements", visible: true },
];

function SortableSidebarTab({
  id,
  index,
  visible,
  activeSection,
  setActiveSection,
  toggleVisibility,
}) {
  const { ref, handleRef, isDragging } = useSortable({ id, index });

  const displayLabel = id.charAt(0).toUpperCase() + id.slice(1);
  const isActive = activeSection === id;

  return (
    <div
      ref={ref}
      style={{ zIndex: isDragging ? 30 : 1 }}
      className={`group mb-1.5 flex w-full cursor-pointer items-center justify-between rounded-xl text-sm transition-all ${
        isActive
          ? "bg-primary text-primary-foreground shadow-sm shadow-primary/25"
          : "text-foreground hover:bg-surface"
      } ${!visible && !isActive ? "opacity-50" : ""} ${
        isDragging ? "opacity-70 shadow-lg" : ""
      }`}
      onClick={() => setActiveSection(id)}
    >
      <button
        type="button"
        className={`select-none rounded-xl py-2.5 pl-3 text-left text-[12px] font-semibold transition-all ${
          !visible ? "line-through opacity-70" : ""
        }`}
      >
        {displayLabel}
      </button>

      <div className="flex items-center gap-0.5 rounded-xl pl-1 opacity-0 transition-opacity duration-150 group-hover:opacity-100">
        <button
          type="button"
          onClick={(event) => {
            event.stopPropagation();
            toggleVisibility(id);
          }}
          className={`rounded-lg p-1.5 transition-colors hover:bg-foreground/10 ${
            isActive ? "text-primary-foreground/70" : "text-muted-foreground"
          }`}
          title={visible ? "Hide section" : "Show section"}
        >
          {visible ? <Eye size={14} /> : <EyeOff size={14} />}
        </button>

        <div
          ref={handleRef}
          className={`cursor-grab rounded-lg p-1.5 transition-colors hover:bg-foreground/10 ${
            isActive ? "text-primary-foreground/70" : "text-muted-foreground"
          }`}
        >
          <GripVertical size={14} />
        </div>
      </div>
    </div>
  );
}

export default function ResumeSidebar({
  activeSection,
  setActiveSection,
  resumeData,
  setResumeData,
}) {
  const sectionOrder = resumeData?.section_order || DEFAULT_ORDER;

  const handleDragEnd = (event) => {
    if (event.canceled) return;

    const { source } = event.operation;
    if (!isSortable(source)) return;

    const { initialIndex, index } = source;
    if (initialIndex === index) return;

    setResumeData((prev) => {
      const current = prev?.section_order || DEFAULT_ORDER;
      const updated = [...current];
      const [moved] = updated.splice(initialIndex, 1);
      updated.splice(index, 0, moved);
      return { ...prev, section_order: updated };
    });
  };

  const toggleVisibility = (id) => {
    setResumeData((prev) => {
      const current = prev?.section_order || DEFAULT_ORDER;
      return {
        ...prev,
        section_order: current.map((section) =>
          section.id === id ? { ...section, visible: !section.visible } : section
        ),
      };
    });
  };

  return (
    <div className="w-full rounded-2xl border border-border bg-card p-2.5">
      <button
        type="button"
        className={`mb-1.5 w-full rounded-xl p-2.5 text-left text-[12px] font-semibold transition-all ${
          activeSection === "basics"
            ? "bg-primary text-primary-foreground shadow-sm shadow-primary/25"
            : "text-foreground hover:bg-surface"
        }`}
        onClick={() => setActiveSection("basics")}
      >
        Basics
      </button>

      <DragDropProvider onDragEnd={handleDragEnd}>
        <div className="w-full">
          {sectionOrder.map((section, index) => (
            <SortableSidebarTab
              key={section.id}
              id={section.id}
              index={index}
              visible={section.visible}
              activeSection={activeSection}
              setActiveSection={setActiveSection}
              toggleVisibility={toggleVisibility}
            />
          ))}
        </div>
      </DragDropProvider>
    </div>
  );
}
