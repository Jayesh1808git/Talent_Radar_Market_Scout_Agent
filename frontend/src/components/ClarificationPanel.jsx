
import { useState } from "react";
import { MessageCircleQuestion, Send, MapPin, BriefcaseBusiness } from "lucide-react";

export default function ClarificationPanel({
  interrupt,
  onSubmit,
  loading = false
}) {
  const payload = interrupt?.value || {};

  const questions =
    payload.questions ||
    payload.clarifying_questions ||
    (payload.question ? [payload.question] : []);

  const requiredFields = payload.required_fields || [];

  const needsRole =
    requiredFields.includes("role_specialization") ||
    questions.some((q) => q.toLowerCase().includes("special"));

  const needsLocation =
    requiredFields.includes("location_scope") ||
    questions.some((q) =>
      q.toLowerCase().includes("state") ||
      q.toLowerCase().includes("city") ||
      q.toLowerCase().includes("location")
    );

  const [role, setRole] = useState("");
  const [locationScope, setLocationScope] = useState("statewide");
  const [city, setCity] = useState("");
  const [additionalAnswer, setAdditionalAnswer] = useState("");

  const message =
    payload.message ||
    "The agent needs a little more context before proceeding.";

  function handleSubmit(e) {
    e.preventDefault();

    const response = {};

    if (needsRole) {
      if (!role.trim()) return;
      response.role = role.trim();
    }

    if (needsLocation) {
      if (locationScope === "city") {
        if (!city.trim()) return;

        // A city-specific answer narrows the original location.
        response.location = city.trim();
        response.location_scope = city.trim();
      } else {
        response.location_scope = "statewide";
      }
    }

    if (!needsRole && !needsLocation) {
      if (!additionalAnswer.trim()) return;
      response.answer = additionalAnswer.trim();
    }

    onSubmit(response);
  }

  return (
    <div className="workflow-card">
      <div className="workflow-heading">
        <div className="workflow-icon">
          <MessageCircleQuestion size={22} />
        </div>

        <div>
          <span className="eyebrow">MORE INFORMATION NEEDED</span>
          <h2>Let's clarify your requirements</h2>
          <p>
            Answer the following questions so the agent can refine its search.
          </p>
        </div>
      </div>

      <div className="workflow-message">
        {message}
      </div>

      {questions.length > 0 && (
        <div className="clarification-questions">
          {questions.map((question, index) => (
            <div className="clarification-question" key={index}>
              <strong>{index + 1}. {question}</strong>
            </div>
          ))}
        </div>
      )}

      <form onSubmit={handleSubmit}>
        {needsRole && (
          <div className="form-group">
            

            <div className="clarification-field">
  <label htmlFor="role-specialization">
    <BriefcaseBusiness size={16} />
    Specify the job specialization
  </label>

  <input
    id="role-specialization"
    type="text"
    value={role}
    onChange={(e) => setRole(e.target.value)}
    placeholder="e.g. Software Engineer, Data Scientist, AI Engineer"
    disabled={loading}
    required
  />
</div>
          </div>
        )}

        {needsLocation && (
          <div className="form-group">
            <label htmlFor="location-scope">
              <MapPin size={16} />
              Location scope
            </label>

            <select
              id="location-scope"
              value={locationScope}
              onChange={(e) => setLocationScope(e.target.value)}
              disabled={loading}
            >
              <option value="statewide">Entire state / region</option>
              <option value="city">Specific city</option>
            </select>

            {locationScope === "city" && (
              <input
                type="text"
                value={city}
                onChange={(e) => setCity(e.target.value)}
                placeholder="Enter city, e.g. Austin"
                disabled={loading}
                required
              />
            )}
          </div>
        )}

        {!needsRole && !needsLocation && (
          <div className="form-group">
            <label htmlFor="additional-answer">
              Your response
            </label>

            <textarea
              id="additional-answer"
              rows={4}
              value={additionalAnswer}
              onChange={(e) => setAdditionalAnswer(e.target.value)}
              placeholder="Enter your clarification..."
              disabled={loading}
              required
            />
          </div>
        )}

        <div className="workflow-actions">
          <button
            type="submit"
            className="primary-button"
            disabled={
              loading ||
              (needsRole && !role.trim()) ||
              (needsLocation &&
                locationScope === "city" &&
                !city.trim()) ||
              (!needsRole &&
                !needsLocation &&
                !additionalAnswer.trim())
            }
          >
            <Send size={16} />
            {loading ? "Submitting..." : "Submit answers"}
          </button>
        </div>
      </form>
    </div>
  );
}
