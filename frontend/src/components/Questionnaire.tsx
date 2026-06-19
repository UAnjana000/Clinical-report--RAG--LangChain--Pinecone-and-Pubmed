import { useState } from "react";
import type { QuestionnaireBranch } from "@/types/questionnaire";

interface QuestionnaireProps {
  branches: QuestionnaireBranch[];
  onSubmit: (answers: Record<string, string>) => void;
  isSubmitting?: boolean;
}

export function Questionnaire({ branches, onSubmit, isSubmitting = false }: QuestionnaireProps) {
  const [answers, setAnswers] = useState<Record<string, string>>({});

  if (branches.length === 0) {
    return <p className="muted text-sm">No questionnaire branches for this report.</p>;
  }

  return (
    <div className="space-y-4">
      {branches.map((branch) => (
        <div key={branch.finding} className="card space-y-3">
          <h4 className="font-medium text-[#00FFFF]">{branch.finding}</h4>
          {branch.questions.map((q) => {
            const key = `${branch.finding}::${q}`;
            return (
              <div key={key}>
                <label className="mb-1 block text-sm">{q}</label>
                <input
                  className="input"
                  value={answers[key] ?? ""}
                  onChange={(e) => setAnswers((prev) => ({ ...prev, [key]: e.target.value }))}
                />
              </div>
            );
          })}
        </div>
      ))}
      <button
        type="button"
        className="btn-primary"
        disabled={isSubmitting}
        onClick={() => onSubmit(answers)}
      >
        {isSubmitting ? "Saving..." : "Save Responses"}
      </button>
    </div>
  );
}
