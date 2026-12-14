
import {
  CheckCircle2,
  Circle,
  LoaderCircle,
  Search,
  BrainCircuit,
  FileText,
} from "lucide-react";

const stages = [
  {
    key: "search",
    label: "Collecting job postings",
    icon: Search,
  },
  {
    key: "analysis",
    label: "Analyzing skills and compensation",
    icon: BrainCircuit,
  },
  {
    key: "report",
    label: "Generating market intelligence report",
    icon: FileText,
  },
];

export default function ResearchProgress({ status, runNotes = [] }) {
  const completed = status === "completed";

  let activeIndex = 0;

  if (status === "jobs_fetched") {
    activeIndex = 1;
  } else if (
    status === "analysis_completed" ||
    status === "brief_pending"
  ) {
    activeIndex = 2;
  } else if (completed) {
    activeIndex = 3;
  }

  const statusMessages = {
    search_broadened:
      "Not enough relevant postings were found. The agent is broadening its search criteria.",
    jobs_fetched:
      "Job postings have been collected. The agent is preparing market analysis.",
    analysis_completed:
      "Market analysis is complete. The agent is preparing your final report.",
    brief_pending:
      "Your market insights are ready. Generating the structured report.",
    completed:
      "Your market research report is ready.",
  };

  const progressWidth = completed
    ? 100
    : activeIndex === 2
    ? 75
    : activeIndex === 1
    ? 40
    : status === "search_broadened"
    ? 25
    : 15;

  return (
    <div className="workflow-card">
      <div className="workflow-heading">
        <div className="workflow-icon">
          <LoaderCircle
            size={22}
            className={!completed ? "spin" : ""}
          />
        </div>

        <div>
          <span className="eyebrow">AGENT EXECUTION</span>

          <h2>
            {completed
              ? "Research completed"
              : status === "search_broadened"
              ? "Broadening your search"
              : "Research in progress"}
          </h2>

          <p>
            {statusMessages[status] ||
              "Your agent is processing the hiring market data."}
          </p>
        </div>
      </div>

      <div className="progress-track">
        <div
          className="progress-fill"
          style={{ width: `${progressWidth}%` }}
        />
      </div>

      <div className="progress-stages">
        {stages.map((stage, index) => {
          const Icon = stage.icon;

          const done = completed || index < activeIndex;
          const active = !completed && index === activeIndex;

          return (
            <div className="progress-stage" key={stage.key}>
              <div
                className={`stage-icon ${
                  done ? "done" : active ? "active" : ""
                }`}
              >
                {done ? (
                  <CheckCircle2 size={19} />
                ) : active ? (
                  <LoaderCircle size={19} className="spin" />
                ) : (
                  <Circle size={19} />
                )}
              </div>

              <div>
                <strong>{stage.label}</strong>
                <span>
                  {done
                    ? "Completed"
                    : active
                    ? status === "search_broadened"
                      ? "Expanding search criteria"
                      : "In progress"
                    : "Waiting"}
                </span>
              </div>
            </div>
          );
        })}
      </div>

      {runNotes.length > 0 && (
        <div className="run-notes">
          <h3>Agent activity</h3>

          {runNotes.map((note, index) => (
            <p key={index}>{note}</p>
          ))}
        </div>
      )}
    </div>
  );
}
