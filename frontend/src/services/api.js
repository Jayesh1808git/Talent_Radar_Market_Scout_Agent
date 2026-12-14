
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

async function apiRequest(endpoint, options = {}) {
  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const message =
      data?.detail ||
      data?.message ||
      `API request failed with status ${response.status}`;

    throw new Error(
      typeof message === "string" ? message : JSON.stringify(message)
    );
  }

  return data;
}

// Start a new market research run.
export async function createResearchRun(hiringRequest) {
  return apiRequest("/api/runs", {
    method: "POST",
    body: JSON.stringify(hiringRequest),
  });
}

// Resume an existing LangGraph run.
export async function resumeResearchRun(threadId, response) {
  return apiRequest(
    `/api/runs/${encodeURIComponent(threadId)}/resume`,
    {
      method: "POST",
      body: JSON.stringify({ response }),
    }
  );
}
