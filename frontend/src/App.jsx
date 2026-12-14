import SearchPlanApproval from "./components/SearchPlanApproval";
import ClarificationPanel from "./components/ClarificationPanel";
import ResearchProgress from "./components/ResearchProgress";
import ReportView from "./components/ReportView";
import { createResearchRun, resumeResearchRun } from "./services/api";
import { useState } from "react";
import HiringForm from "./components/HiringForm";
import {
  Search,
  BriefcaseBusiness,
  ChartNoAxesCombined,
  FileText,
  Settings,
  Bell,
  ArrowUpRight,
  MapPin,
  Sparkles,
  Clock3,
  Users,
  ChevronRight,
} from "lucide-react";

import "./index.css";

function App() {
  const [activeTab, setActiveTab] = useState("Overview");
  
  const [runResponse, setRunResponse] = useState(null);
  const [workflowLoading, setWorkflowLoading] = useState(false);
  const [workflowError, setWorkflowError] = useState("");

  const currentInterrupt = runResponse?.interrupt_data?.[0] || null;

  const interruptType = currentInterrupt?.value?.type;

  function handleRunCreated(result) {
    setRunResponse(result);
    setWorkflowError("");

    if (result.errors?.length) {
      setWorkflowError(result.errors.join("\n"));
    }

    console.log("Research run response:", result);
  }

  async function resumeWorkflow(response) {
    if (!runResponse?.thread_id) {
      setWorkflowError("Missing research thread ID. Please start a new research run.");
      return;
    }

    try {
      setWorkflowLoading(true);
      setWorkflowError("");

      const result = await resumeResearchRun(
        runResponse.thread_id,
        response
      );

      setRunResponse(result);

      if (result.errors?.length) {
        setWorkflowError(result.errors.join("\n"));
      }

      console.log("Resumed workflow response:", result);
    } catch (error) {
      setWorkflowError(error.message || "Unable to resume research.");
    } finally {
      setWorkflowLoading(false);
    }
  }

  function handleApproveSearch() {
    resumeWorkflow({
      approved: true,
      feedback: ""
    });
  }

  function handleRequestSearchChanges(feedback) {
    resumeWorkflow({
      approved: false,
      feedback
    });
  }

  function handleClarificationSubmit(answer) {
    resumeWorkflow(answer);
  }

  function handleStartOver() {
    setRunResponse(null);
    setWorkflowError("");
    setActiveTab("New Research");
  }


  const navigation = [
    { name: "Overview", icon: ChartNoAxesCombined },
    { name: "New Research", icon: Search },
    { name: "Reports", icon: FileText },
  ];

  function renderWorkflow() {
    if (!runResponse) return null;

    if (runResponse.status === "completed" && runResponse.final_brief) {
      return (
        <ReportView
          brief={runResponse.final_brief}
          markdown={runResponse.markdown_report}
          marketStatistics={runResponse.market_statistics}
        />
      );
    }

    if (runResponse.interrupted && interruptType === "search_plan_approval") {
      return (
        <SearchPlanApproval
          interrupt={currentInterrupt}
          onApprove={handleApproveSearch}
          onRequestChanges={handleRequestSearchChanges}
          loading={workflowLoading}
        />
      );
    }

    if (runResponse.interrupted && interruptType === "clarification") {
      return (
        <ClarificationPanel
          interrupt={currentInterrupt}
          onSubmit={handleClarificationSubmit}
          loading={workflowLoading}
        />
      );
    }

    if (
      ["jobs_fetched", "analysis_completed", "brief_pending","search_broadened"].includes(
        runResponse.status
      )
    ) {
      return (
        <ResearchProgress
          status={runResponse.status}
          runNotes={runResponse.run_notes || []}
        />
      );
    }

    if (runResponse.status === "completed") {
      return (
        <div className="workflow-card">
          <h2>Research completed</h2>
          <p>The workflow completed, but no structured report was returned.</p>
          <button className="secondary-button" onClick={handleStartOver}>
            Start another research run
          </button>
        </div>
      );
    }

    return (
      <div className="workflow-card">
        <h2>Research status: {runResponse.status || "Unknown"}</h2>
        <p>Thread ID: {runResponse.thread_id}</p>
      </div>
    );
  }


  return (
    <div className="app-layout">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <Sparkles size={21} />
          </div>
          <div>
            <h2>TalentScout</h2>
            <span>MARKET INTELLIGENCE</span>
          </div>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav className="navigation">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                className={`nav-item ${
                  activeTab === item.name ? "active" : ""
                }`}
                onClick={() => setActiveTab(item.name)}
              >
                <Icon size={18} />
                <span>{item.name}</span>
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <button className="nav-item">
            <Settings size={18} />
            <span>Settings</span>
          </button>

          <div className="user-profile">
            <div className="avatar">JS</div>
            <div>
              <strong>Research Workspace</strong>
              <span>Personal account</span>
            </div>
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <ChevronRight size={15} /> {activeTab}
          </div>

          <div className="topbar-actions">
            <button className="icon-button" aria-label="Notifications">
              <Bell size={19} />
            </button>
            <div className="avatar">JS</div>
          </div>
        </header>

        <section className="page-content">
          {workflowError && (
          <div className="form-error">
            {workflowError}
          </div>
        )}

          {activeTab === "New Research" && runResponse ? (
            <div className="workflow-container">
              <button
                className="text-button"
                onClick={handleStartOver}
              >
                ← Start new research
              </button>

              {renderWorkflow()}
            </div>
          ) :activeTab === "New Research" ? (
              <HiringForm onRunCreated={handleRunCreated} />
            ) : (
              <>
                <div className="welcome-section">
            <div>
              <div className="eyebrow">
                <Sparkles size={14} />
                AI-POWERED TALENT INTELLIGENCE
              </div>

              <h1>Talent Market Scout</h1>

              <p>
                Understand hiring demand, discover skill trends, and
                make data-driven recruitment decisions.
              </p>
            </div>

            <button
              className="primary-button"
              onClick={() => setActiveTab("New Research")}
            >
              <Search size={17} />
              Start new research
              <ArrowUpRight size={16} />
            </button>
          </div>

          <div className="stats-grid">
            <StatCard
              icon={<BriefcaseBusiness />}
              label="Jobs analyzed"
              value="64"
              change="Mumbai · AI Engineer"
            />

            <StatCard
              icon={<Clock3 />}
              label="Recent postings"
              value="26.6%"
              change="Posted in last 7 days"
            />

            <StatCard
              icon={<Users />}
              label="Employers identified"
              value="28"
              change="Across analyzed postings"
            />

            <StatCard
              icon={<ChartNoAxesCombined />}
              label="Hiring outlook"
              value="Moderate"
              change="Medium confidence"
            />
          </div>

          <div className="content-grid">
            <section className="panel research-panel">
              <div className="panel-heading">
                <div>
                  <h3>Start a market analysis</h3>
                  <p>Define your hiring requirements.</p>
                </div>
                <div className="panel-icon">
                  <Search size={19} />
                </div>
              </div>

              <div className="form-preview">
                <label>Job role</label>
                <div className="input-preview">
                  AI Engineer
                </div>

                <label>Location</label>
                <div className="input-preview">
                  <MapPin size={16} />
                  Mumbai, India
                </div>

                <label>Seniority</label>
                <div className="input-preview">
                  Entry level
                </div>

                <button
                  className="primary-button full-width"
                  onClick={() => setActiveTab("New Research")}
                >
                  Configure research
                  <ChevronRight size={17} />
                </button>
              </div>
            </section>

            <section className="panel activity-panel">
              <div className="panel-heading">
                <div>
                  <h3>Recent research</h3>
                  <p>Your latest market intelligence.</p>
                </div>

                <button className="text-button">
                  View all
                </button>
              </div>

              <div className="research-item">
                <div className="research-icon">
                  <BriefcaseBusiness size={19} />
                </div>

                <div className="research-details">
                  <strong>AI Engineer</strong>
                  <span>Mumbai · 64 postings</span>
                </div>

                <span className="status-pill">Completed</span>
              </div>

              <div className="research-item">
                <div className="research-icon">
                  <FileText size={19} />
                </div>

                <div className="research-details">
                  <strong>Market intelligence report</strong>
                  <span>JSON + Markdown generated</span>
                </div>

                <ArrowUpRight size={17} />
              </div>
            </section>
          </div>

          <div className="insight-banner">
            <div className="insight-symbol">
              <Sparkles size={20} />
            </div>

            <div>
              <strong>Research powered by real job market data</strong>
              <p>
                Your agent collects postings, analyzes required skills,
                and generates evidence-based hiring insights.
              </p>
            </div>
          </div>

          <footer>
            TalentScout · AI-powered Talent Market Intelligence
          </footer>
              </>
            )}
          
        </section>
      </main>
    </div>
  );
}

function StatCard({ icon, label, value, change }) {
  return (
    <div className="stat-card">
      <div className="stat-top">
        <span>{label}</span>
        <div className="stat-icon">{icon}</div>
      </div>

      <h2>{value}</h2>
      <p>{change}</p>
    </div>
  );
}

export default App;
