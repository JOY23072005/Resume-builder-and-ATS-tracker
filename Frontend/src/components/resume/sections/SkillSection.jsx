import { X } from "lucide-react";
import { useState } from "react";

export default function SkillSection({ resumeData, setResumeData }) {
  const [skill, setSkill] = useState("");

  const addSkill = () => {
    if (!skill.trim()) return;

    setResumeData({
      ...resumeData,
      skills: [...resumeData.skills, skill.trim()],
    });

    setSkill("");
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      addSkill();
    }
  };

  const removeSkill = (index) => {
    setResumeData({
      ...resumeData,
      skills: resumeData.skills.filter((_, i) => i !== index),
    });
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center gap-2">
        <input
          className="field flex-1"
          value={skill}
          placeholder="React, TypeScript, Figma…"
          onKeyDown={handleKeyDown}
          onChange={(e) => {
            if (e.target.value.at(-1) === ",") {
              return addSkill();
            }
            setSkill(e.target.value);
          }}
        />

        <button type="button" className="btn-add shrink-0" onClick={addSkill}>
          Add
        </button>
      </div>

      <div className="flex flex-wrap gap-2">
        {resumeData.skills.map((skill, index) => (
          <span
            key={index}
            className="inline-flex items-center gap-1.5 rounded-full bg-primary/10 px-3 py-1.5 text-xs font-medium text-primary"
          >
            {skill}
            <button
              type="button"
              className="rounded-full p-0.5 transition hover:bg-primary/15"
              onClick={() => removeSkill(index)}
              aria-label={`Remove ${skill}`}
            >
              <X size={12} />
            </button>
          </span>
        ))}
      </div>
    </div>
  );
}
