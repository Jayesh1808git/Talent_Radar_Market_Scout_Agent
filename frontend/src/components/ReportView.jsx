
import {
  BriefcaseBusiness,
  Users,
  TrendingUp,
  Download,
  CheckCircle2,
} from "lucide-react";

export default function ReportView({
  brief,
  markdown,
  marketStatistics,
}) {
  if (!brief) return null;

  const insights = brief.insights || [];
  const recommendations = brief.recommendations || {};
  const outlook = brief.hiring_outlook || {};
  const runNotes = brief.run_notes || {};

  const demand = marketStatistics?.demand || {};

  function downloadReport() {
    const content =
      markdown ||
      `# Talent Market Brief\n\n${JSON.stringify(brief, null, 2)}`;

    const blob = new Blob([content], {
      type: "text/markdown;charset=utf-8",
    });

    const url = URL.createObjectURL(blob);
    const anchor = document.createElement("a");

    anchor.href = url;
    anchor.download = "talent-market-brief.md";
    anchor.click();

    URL.revokeObjectURL(url);
  }

  return (
    <div className="report-container">
      <div className="report-header">
        <div>
          <span className="eyebrow">MARKET INTELLIGENCE REPORT</span>
          <h1>{brief.role || "Talent Market Analysis"}</h1>
          <p>
            {brief.location || "Location not specified"} ·{" "}
            {brief.report_date || ""}
          </p>
        </div>

        <button className="secondary-button" onClick={downloadReport}>
          <Download size={16} />
          Download report
        </button>
      </div>

      <div className="report-stats">
        <div className="report-stat">
          <BriefcaseBusiness size={20} />
          <span>Total postings</span>
          <strong>
            {runNotes.postings_analysed ??
              brief.recommendations?.postings_analysed ??
              "—"}
          </strong>
        </div>

        <div className="report-stat">
          <Users size={20} />
          <span>Employers</span>
          <strong>{demand.unique_employers ?? "—"}</strong>
        </div>

        <div className="report-stat">
          <TrendingUp size={20} />
          <span>Hiring outlook</span>
          <strong>{outlook.category || "Not available"}</strong>
        </div>
      </div>

      {/* 1. Summary */}
      <section className="panel report-section">
        <h2>1. Summary</h2>
        <p>{brief.summary || "No summary available."}</p>
      </section>

      {/* 2. Insights */}
      <section className="panel report-section">
        <h2>2. Market Insights</h2>

        {insights.length > 0 ? (
          insights.map((item, index) => (
            <div className="recommendation" key={index}>
              <div>
                <strong>{item.finding}</strong>
                <p>
                  Evidence: {item.evidence_count} postings
                </p>
                <p>
                  <span className="status-pill">
                    {item.confidence} confidence
                  </span>
                </p>
                <p>{item.confidence_reason}</p>
              </div>
            </div>
          ))
        ) : (
          <p>No market insights available.</p>
        )}
      </section>

      {/* 3. Recommendations */}
      <section className="panel report-section">
        <h2>3. Recommendations</h2>

        <div className="recommendation">
          <CheckCircle2 size={18} />
          <div>
            <strong>Suggested job title</strong>
            <p>{recommendations.suggested_job_title || "Not available"}</p>
          </div>
        </div>

        <div className="recommendation">
          <CheckCircle2 size={18} />
          <div>
            <strong>Salary band</strong>
            <p>{recommendations.salary_band || "Insufficient data"}</p>
          </div>
        </div>

        <div className="recommendation">
          <CheckCircle2 size={18} />
          <div>
            <strong>Top skills</strong>
            <p>
              {recommendations.top_skills?.join(", ") ||
                "No skill data available"}
            </p>
          </div>
        </div>
      </section>

      {/* 4. Hiring outlook */}
      <section className="panel report-section">
        <h2>4. Hiring Outlook</h2>
        <strong>{outlook.category || "Not available"}</strong>
        <p>{outlook.reason || "No explanation available."}</p>
      </section>

      {/* 5. Run notes */}
      <section className="panel report-section">
        <h2>5. Run Notes</h2>

        <p>
          <strong>Postings analysed:</strong>{" "}
          {runNotes.postings_analysed ?? "—"}
        </p>

        <h3>Questions asked</h3>
        {runNotes.questions_asked?.length > 0 ? (
          <ul>
            {runNotes.questions_asked.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        ) : (
          <p>No clarification questions required.</p>
        )}

        <h3>Answers received</h3>
        {runNotes.answers_received?.length > 0 ? (
          <ul>
            {runNotes.answers_received.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        ) : (
          <p>No clarification answers recorded.</p>
        )}

        <h3>Assumptions</h3>
        {runNotes.assumptions?.length > 0 ? (
          <ul>
            {runNotes.assumptions.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        ) : (
          <p>No additional assumptions recorded.</p>
        )}
      </section>
    </div>
  );
}
