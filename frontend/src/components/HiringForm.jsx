
import { useState } from "react";
import {
  Search,
  MapPin,
  BriefcaseBusiness,
  Sparkles,
  LoaderCircle,
} from "lucide-react";

import { createResearchRun } from "../services/api";

function HiringForm({ onRunCreated }) {
  const [formData, setFormData] = useState({
    role: "",
    location: "",
    seniority: "entry_level",
    employment_type: "full_time",
    work_mode: "any",
    currency: "INR",
    additional_details: "",
  });

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function handleChange(event) {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  }

  async function handleSubmit(event) {
    event.preventDefault();

    setError("");
    setLoading(true);

    try {
      const result = await createResearchRun(formData);

      // Pass the backend response to the parent component.
      onRunCreated?.(result);
    } catch (err) {
      console.error("Research request failed:", err);
      setError(err.message || "Unable to start research.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="hiring-form-container">
      <div className="form-intro">
        <div className="form-intro-icon">
          <Sparkles size={20} />
        </div>

        <div>
          <h2>Configure your research</h2>
          <p>
            Tell the agent what talent market you want to investigate.
          </p>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="hiring-form">
        <div className="form-field">
          <label htmlFor="role">
            <BriefcaseBusiness size={15} />
            Job role *
          </label>

          <input
            id="role"
            name="role"
            type="text"
            placeholder="e.g. AI Engineer"
            value={formData.role}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-field">
          <label htmlFor="location">
            <MapPin size={15} />
            Location *
          </label>

          <input
            id="location"
            name="location"
            type="text"
            placeholder="e.g. Mumbai, India"
            value={formData.location}
            onChange={handleChange}
            required
          />
        </div>

        <div className="form-row">
          <div className="form-field">
            <label htmlFor="seniority">Seniority</label>

            <select
              id="seniority"
              name="seniority"
              value={formData.seniority}
              onChange={handleChange}
            >
              <option value="entry_level">Entry level</option>
              <option value="mid_level">Mid level</option>
              <option value="senior">Senior</option>
              <option value="lead">Lead</option>
              <option value="any">Any level</option>
            </select>
          </div>

          <div className="form-field">
            <label htmlFor="employment_type">
              Employment type
            </label>

            <select
              id="employment_type"
              name="employment_type"
              value={formData.employment_type}
              onChange={handleChange}
            >
              <option value="full_time">Full time</option>
              <option value="part_time">Part time</option>
              <option value="contract">Contract</option>
              <option value="internship">Internship</option>
              <option value="any">Any</option>
            </select>
          </div>
        </div>

        <div className="form-field">
          <label htmlFor="work_mode">Work arrangement</label>

          <select
            id="work_mode"
            name="work_mode"
            value={formData.work_mode}
            onChange={handleChange}
          >
            <option value="any">Any arrangement</option>
            <option value="onsite">On-site</option>
            <option value="hybrid">Hybrid</option>
            <option value="remote">Remote</option>
          </select>
        </div>

        <div className="form-field">
          <label htmlFor="currency">Compensation currency</label>

          <select
            id="currency"
            name="currency"
            value={formData.currency}
            onChange={handleChange}
          >
            <option value="INR">INR (₹)</option>
            <option value="USD">USD ($)</option>
            <option value="GBP">GBP (£)</option>
            <option value="EUR">EUR (€)</option>
          </select>
        </div>

        <div className="form-field">
          <label htmlFor="additional_details">
            Additional hiring requirements
          </label>

          <textarea
            id="additional_details"
            name="additional_details"
            rows="4"
            placeholder="e.g. Candidates with Python, LLM, RAG and LangGraph experience..."
            value={formData.additional_details}
            onChange={handleChange}
          />
        </div>

        {error && (
          <div className="form-error" role="alert">
            {error}
          </div>
        )}

        <button
          type="submit"
          className="primary-button submit-button"
          disabled={loading}
        >
          {loading ? (
            <>
              <LoaderCircle className="spin" size={17} />
              Starting research...
            </>
          ) : (
            <>
              <Search size={17} />
              Start market research
            </>
          )}
        </button>

        <p className="form-footnote">
          Your AI agent will collect real job postings and analyze
          the talent market.
        </p>
      </form>
    </div>
  );
}

export default HiringForm;
