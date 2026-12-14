from langgraph.graph import StateGraph, START, END
from app.graph.nodes import generate_brief_node
from app.graph.state import TalentScoutState
from app.graph.nodes import (
    intake_node,
    clarification_node,
    search_planning_node,
    approve_search_plan_node,
    fetch_jobs_node,
    analyze_market_node,
    generate_brief_node,
    broaden_search_node
)
from app.graph.analysis_nodes import (
    prepare_analysis_node,
    analyze_batch_node,
    merge_analysis_node,
    dispatch_analysis_batches,
)
from app.graph.edges import (
    route_after_clarification,
    route_after_intake,
    route_after_approval,
    route_after_fetch
)
from app.graph.nodes import clarification_unresolved_node

def build_graph(checkpointer=None):
    builder = StateGraph(TalentScoutState)

    builder.add_node("intake", intake_node)
    builder.add_node("clarify", clarification_node)
    builder.add_node("plan_search", search_planning_node)
    builder.add_node("approve_search_plan", approve_search_plan_node)
    builder.add_node("fetch_jobs", fetch_jobs_node)
    builder.add_node("prepare_analysis", prepare_analysis_node)
    builder.add_node("analyze_batch", analyze_batch_node)
    builder.add_node("merge_analysis", merge_analysis_node)
    builder.add_node("generate_brief", generate_brief_node)
    builder.add_node("broaden_search", broaden_search_node)
    builder.add_node(
    "clarification_unresolved",
    clarification_unresolved_node,
)

    builder.add_edge(START, "intake")

    builder.add_conditional_edges(
        "intake",
        route_after_intake,
        {
            "clarify": "clarify",
            "plan_search": "plan_search",
        },
    )

    # A clarified request continues into search planning.
    builder.add_conditional_edges(
    "clarify",
    route_after_clarification,
    {
        "clarify": "clarify",
        "plan_search": "plan_search",
        "clarification_unresolved": "clarification_unresolved",
    },
)

    builder.add_edge("clarification_unresolved", END)

    # Search plan must be approved before fetching listings.
    builder.add_edge("plan_search", "approve_search_plan")

    builder.add_conditional_edges(
        "approve_search_plan",
        route_after_approval,
        {
            "fetch_jobs": "fetch_jobs",
            "end": END,
        },
    )

    builder.add_conditional_edges(
    "fetch_jobs",
    route_after_fetch,
    {
        "broaden_search": "broaden_search",
        "analyze": "prepare_analysis",
    },
    )
    builder.add_conditional_edges(
    "prepare_analysis",
    dispatch_analysis_batches,
    )

    builder.add_edge("analyze_batch", "merge_analysis")
    builder.add_edge("merge_analysis", "generate_brief")
    builder.add_edge("generate_brief", END)

    return builder.compile(checkpointer=checkpointer)