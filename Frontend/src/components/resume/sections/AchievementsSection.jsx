import { DragDropProvider } from "@dnd-kit/react";
import { useSortableSection } from "../../../hooks/useSortableSection";
import SortableCardShell from "../../SortableCardShell";

export default function AchievementsSection({ resumeData, setResumeData }) {
  const { items: achievements, handleDragEnd, addItem, updateItem, removeItem } =
    useSortableSection(resumeData, setResumeData, "achievements", "ach");

  const addAchievement = () => addItem({ id: crypto.randomUUID(), title: "" });

  return (
    <div className="space-y-4">
      <DragDropProvider onDragEnd={handleDragEnd}>
        <div className="space-y-3">
          {achievements.map((ach, index) => (
            <SortableCardShell key={ach.id} id={ach.id} index={index} label={`Achievement #${index + 1}`}>
              <label className="block">
                <span className="field-label">Title</span>
                <input
                  className="field"
                  placeholder="Hackathon winner, open source contributor…"
                  value={ach.title || ""}
                  onChange={(e) => updateItem(index, "title", e.target.value)}
                />
              </label>
              <div className="border-t border-border pt-2">
                <button type="button" className="btn-remove" onClick={() => removeItem(index)}>
                  Remove achievement
                </button>
              </div>
            </SortableCardShell>
          ))}
        </div>
      </DragDropProvider>

      <button type="button" className="btn-add" onClick={addAchievement}>
        + Add achievement
      </button>
    </div>
  );
}
