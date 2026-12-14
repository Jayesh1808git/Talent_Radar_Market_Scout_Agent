
import { useState } from "react";
import {
  Search,
  MapPin,
  BriefcaseBusiness,
  CalendarDays,
  CheckCircle2,
  RefreshCw,
  ListFilter
} from "lucide-react";

export default function SearchPlanApproval({
  interrupt,
  onApprove,
  onRequestChanges,
  loading = false
}) {
  const [feedback, setFeedback] = useState("");

  const payload = interrupt?.value || {};
  const plan =
    payload.search_plan ||
    payload.plan ||
    payload.data?.search_plan ||
    payload.data ||
    {};

  const titles = plan.search_titles || [];
  const keywords = plan.search_keywords || [];
  const assumptions = plan.assumptions || [];

  const handleChanges = () => {
    if (!feedback.trim()) {
      alert("Please describe what you want to change.");
      return;
    }
    onRequestChanges(feedback);
  };

  return (
    <div className="workflow-card">
      <div className="workflow-heading">
        <div className="workflow-icon">
          <Search size={22} />
        </div>
        <div>
          <span className="eyebrow">HUMAN APPROVAL REQUIRED</span>
          <h2>Review your search plan</h2>
          <p>
            The agent has prepared a search strategy. Review it before
            collecting job postings.
          </p>
        </div>
      </div>

      {payload.message && (
        <div className="workflow-message">{payload.message}</div>
      )}

      <div className="plan-grid">
        <div className="plan-detail">
            <MapPin size={18} />
            <div>
            <span>Location</span>
            <strong>
                {plan.location || "Not provided"}, {plan.country?.toUpperCase() || ""}
            </strong>
            </div>
        </div>

        <div className="plan-detail">
            <BriefcaseBusiness size={18} />
            <div>
            <span>Seniority</span>
            <strong>{plan.seniority || "Any"}</strong>
            </div>
        </div>

        <div className="plan-detail">
            <ListFilter size={18} />
            <div>
            <span>Employment type</span>
            <strong>{plan.employment_type || "Any"}</strong>
            </div>
        </div>

        <div className="plan-detail">
            <Search size={18} />
            <div>
            <span>Work mode</span>
            <strong>{plan.work_mode || "Any"}</strong>
            </div>
        </div>

        <div className="plan-detail">
            <CalendarDays size={18} />
            <div>
            <span>Posting date range</span>
            <strong>
                Last {plan.date_range_days || 30} days
            </strong>
            </div>
        </div>

        <div className="plan-detail">
            <BriefcaseBusiness size={18} />
            <div>
            <span>Target postings</span>
            <strong>{plan.target_postings || 100}</strong>
            </div>
        </div>

        <div className="plan-detail">
            <ListFilter size={18} />
            <div>
            <span>Currency</span>
            <strong>{plan.currency || "INR"}</strong>
            </div>
        </div>
        </div>

      <div className="plan-section">
        <h3>Job titles</h3>
        {titles.length ? (
          <div className="tag-list">
            {titles.map((title, index) => (
              <span className="tag" key={`${title}-${index}`}>{title}</span>
            ))}
          </div>
        ) : (
          <p className="muted-text">
            The backend has not included the search titles in this interrupt.
          </p>
        )}
      </div>

      <div className="plan-section">
        <h3>Search keywords</h3>
        {keywords.length ? (
          <div className="tag-list">
            {keywords.map((keyword, index) => (
              <span className="tag" key={`${keyword}-${index}`}>
                {keyword}
              </span>
            ))}
          </div>
        ) : (
          <p className="muted-text">No keywords supplied.</p>
        )}
      </div>

      {assumptions.length > 0 && (
        <div className="plan-section">
          <h3>Assumptions</h3>
          <ul className="assumption-list">
            {assumptions.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="plan-section">
        <label htmlFor="plan-feedback">
          Request changes (optional)
        </label>
        <textarea
          id="plan-feedback"
          value={feedback}
          onChange={(e) => setFeedback(e.target.value)}
          placeholder="Example: Include Machine Learning Engineer and GenAI Engineer roles..."
          rows={3}
          disabled={loading}
        />
      </div>

      <div className="workflow-actions">
        <button
          className="secondary-button"
          onClick={handleChanges}
          disabled={loading || !feedback.trim()}
        >
          <RefreshCw size={16} />
          Request changes
        </button>

        <button
          className="primary-button"
          onClick={onApprove}
          disabled={loading}
        >
          <CheckCircle2 size={17} />
          {loading ? "Processing..." : "Approve search"}
        </button>
      </div>
    </div>
  );
}
