import { DragDropProvider } from "@dnd-kit/react";
import { useSortableSection } from "../../../hooks/useSortableSection";
import SortableCardShell from "../../SortableCardShell";
import PointsList from "../../PointsList";
import DateRangePicker from "../../DateRangePicker";

export default function ExperienceSection({ resumeData, setResumeData }) {
  const { items: experience, handleDragEnd, addItem, updateItem, removeItem, addPoint, updatePoint, removePoint } =
    useSortableSection(resumeData, setResumeData, "experience", "exp");

  const addExperience = () =>
    addItem({ id: crypto.randomUUID(), company: "", position: "", points: [""], startDate: "", endDate: "" });

  return (
    <div className="space-y-4">
      <DragDropProvider onDragEnd={handleDragEnd}>
        <div className="space-y-3">
          {experience.map((exp, index) => (
            <SortableCardShell
              key={exp.id}
              id={exp.id}
              index={index}
              label={`Experience #${index + 1}`}
            >
              <div className="grid gap-3 sm:grid-cols-2">
                <label className="block">
                  <span className="field-label">Company</span>
                  <input
                    className="field"
                    placeholder="Acme Inc."
                    value={exp.company || ""}
                    onChange={(e) => updateItem(index, "company", e.target.value)}
                  />
                </label>

                <label className="block">
                  <span className="field-label">Position</span>
                  <input
                    className="field"
                    placeholder="Senior Engineer"
                    value={exp.position || ""}
                    onChange={(e) => updateItem(index, "position", e.target.value)}
                  />
                </label>
              </div>

              <DateRangePicker
                startDate={exp.startDate}
                endDate={exp.endDate}
                currentLabel="Currently Working Here"
                onStartDateChange={(value)=>
                    updateItem(index,"startDate",value)
                }
                onEndDateChange={(value)=>
                    updateItem(index,"endDate",value)
                }
              />

              <PointsList
                points={exp.points}
                itemIndex={index}
                updatePoint={updatePoint}
                removePoint={removePoint}
                addPoint={addPoint}
              />
              <div className="border-t border-border pt-2">
                <button
                  type="button"
                  className="btn-remove"
                  onClick={() => removeItem(index)}
                >
                  Remove experience
                </button>
              </div>
            </SortableCardShell>
          ))}
        </div>
      </DragDropProvider>

      <button type="button" className="btn-add" onClick={addExperience}>
        + Add experience
      </button>
    </div>
  );
}