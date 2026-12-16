import { DragDropProvider } from "@dnd-kit/react";
import { useSortable, isSortable } from "@dnd-kit/react/sortable";
import { GripVertical } from "lucide-react";
import DateRangePicker from "../../DateRangePicker";

function SortableEducationCard({
  id,
  edu,
  index,
  updateEducation,
  removeEducation,
}) {
  const { ref, handleRef, isDragging } = useSortable({ id, index });

  return (
    <div
      ref={ref}
      style={{ zIndex: isDragging ? 10 : 1 }}
      className={`entry-card ${isDragging ? "opacity-60 shadow-xl" : ""}`}
    >
      <div className="entry-card-header">
        <div
          ref={handleRef}
          className="cursor-grab p-1 text-muted-foreground transition-colors hover:text-foreground active:cursor-grabbing"
        >
          <GripVertical size={15} />
        </div>
        <span className="text-[10px] font-bold uppercase tracking-[0.14em] text-muted-foreground">
          Education #{index + 1}
        </span>
      </div>

      <div className="grid gap-3 sm:grid-cols-2">
        <label className="block">
          <span className="field-label">College</span>
          <input
            className="field"
            placeholder="College / University"
            value={edu.college || ""}
            onChange={(e) => updateEducation(index, "college", e.target.value)}
          />
        </label>

        <label className="block">
          <span className="field-label">Degree</span>
          <input
            className="field"
            placeholder="B.Tech in Computer Science"
            value={edu.degree || ""}
            onChange={(e) => updateEducation(index, "degree", e.target.value)}
          />
        </label>
      </div>

      <DateRangePicker
        startDate={edu.startDate}
        endDate={edu.endDate}
        currentLabel="Currently Studying"
        onStartDateChange={(value) =>
          updateEducation(index, "startDate", value)
        }
        onEndDateChange={(value) => updateEducation(index, "endDate", value)}
      />

      <div className="grid gap-3 sm:grid-cols-2">
        <label className="block">
          <span className="field-label">Score type</span>
          <select
            className="field"
            value={edu.scoreType || "CGPA"}
            onChange={(e) => updateEducation(index, "scoreType", e.target.value)}
          >
            <option className="bg-background text-foreground" value="CGPA">
              CGPA
            </option>
            <option className="bg-background text-foreground" value="Percentage">
              Percentage
            </option>
            <option className="bg-background text-foreground" value="GPA">
              GPA
            </option>
            <option className="bg-background text-foreground" value="CPI">
              CPI
            </option>
          </select>
        </label>

        <label className="block">
          <span className="field-label">Score</span>
          <input
            className="field"
            placeholder="8.5"
            value={edu.score || ""}
            onChange={(e) => updateEducation(index, "score", e.target.value)}
          />
        </label>
      </div>

      <div className="border-t border-border pt-2">
        <button
          type="button"
          className="btn-remove"
          onClick={() => removeEducation(index)}
        >
          Remove education
        </button>
      </div>
    </div>
  );
}

export default function EducationSection({ resumeData, setResumeData }) {
  // Backfill missing ids ONCE into real state, instead of regenerating
  // a new id every render. Do this as a normalize-on-write, not on-read.
  const education = resumeData.education || [];

  const handleDragEnd = ({ canceled, operation }) => {
    if (canceled) return;

    const { source } = operation;
    if (!isSortable(source)) return;

    const { initialIndex, index } = source;
    if (initialIndex === index) return;

    setResumeData((prev) => {
      const current = prev.education || [];
      const updated = [...current];
      const [moved] = updated.splice(initialIndex, 1);
      updated.splice(index, 0, moved);
      return { ...prev, education: updated };
    });
  };

  const addEducation = () => {
    setResumeData((prev) => ({
      ...prev,
      education: [
        ...(prev.education || []),
        {
          id: crypto.randomUUID(),
          college: "",
          degree: "",
          scoreType: "CGPA",
          score: "",
          startDate: "",
          endDate: "",
        },
      ],
    }));
  };

  const updateEducation = (index, field, value) => {
    setResumeData((prev) => {
      const current = prev.education || [];
      return {
        ...prev,
        education: current.map((edu, i) =>
          i === index ? { ...edu, [field]: value } : edu
        ),
      };
    });
  };

  const removeEducation = (index) => {
    setResumeData((prev) => {
      const current = prev.education || [];
      return {
        ...prev,
        education: current.filter((_, i) => i !== index),
      };
    });
  };

  return (
    <div className="space-y-4">
      <DragDropProvider onDragEnd={handleDragEnd}>
        <div className="space-y-3">
          {education.map((edu, index) => (
            <SortableEducationCard
              key={edu.id}
              id={edu.id}
              edu={edu}
              index={index}
              updateEducation={updateEducation}
              removeEducation={removeEducation}
            />
          ))}
        </div>
      </DragDropProvider>

      <button type="button" className="btn-add" onClick={addEducation}>
        + Add education
      </button>
    </div>
  );
}
