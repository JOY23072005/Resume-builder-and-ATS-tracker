import { DragDropProvider } from "@dnd-kit/react";
import { useSortableSection } from "../../../hooks/useSortableSection";
import SortableCardShell from "../../SortableCardShell";
import PointsList from "../../PointsList";
import DateRangePicker from "../../DateRangePicker";

export default function ProjectSection({ resumeData, setResumeData }) {
  const { items: projects, handleDragEnd, addItem, updateItem, removeItem, addPoint, updatePoint, removePoint } =
    useSortableSection(resumeData, setResumeData, "projects", "proj");

  const addProject = () =>
    addItem({
      id: crypto.randomUUID(),
      title: "",
      techStack: "",
      startDate: "",
      endDate: "",
      points: [""],
    });

  return (
    <div className="space-y-4">
      <DragDropProvider onDragEnd={handleDragEnd}>
        <div className="space-y-3">
          {projects.map((project, index) => (
            <SortableCardShell key={project.id} id={project.id} index={index} label={`Project #${index + 1}`}>
              <div className="grid gap-3 sm:grid-cols-2">
                <label className="block">
                  <span className="field-label">Title</span>
                  <input
                    className="field"
                    placeholder="Project title"
                    value={project.title || ""}
                    onChange={(e) => updateItem(index, "title", e.target.value)}
                  />
                </label>

                <label className="block">
                  <span className="field-label">Tech stack</span>
                  <input
                    className="field"
                    placeholder="React, Node.js, Postgres"
                    value={project.techStack || ""}
                    onChange={(e) => updateItem(index, "techStack", e.target.value)}
                  />
                </label>
              </div>

              <DateRangePicker
                startDate={project.startDate}
                endDate={project.endDate}
                currentLabel="Ongoing Project"
                onStartDateChange={(value) => updateItem(index, "startDate", value)}
                onEndDateChange={(value) => updateItem(index, "endDate", value)}
              />

              <PointsList
                points={project.points}
                itemIndex={index}
                updatePoint={updatePoint}
                removePoint={removePoint}
                addPoint={addPoint}
              />

              <div className="border-t border-border pt-2">
                <button type="button" className="btn-remove" onClick={() => removeItem(index)}>
                  Remove project
                </button>
              </div>
            </SortableCardShell>
          ))}
        </div>
      </DragDropProvider>

      <button type="button" className="btn-add" onClick={addProject}>
        + Add project
      </button>
    </div>
  );
}
