
import json

from langchain_core.messages import HumanMessage, ToolMessage

from app.config import get_settings
from app.tools.adzuna import search_adzuna_jobs
from langchain_groq import ChatGroq


async def search_jobs_with_agent(
    query: str,
    location: str,
    country: str = "in",
    employment_type: str = "any",
    page: int = 1,
    results_per_page: int = 50,
    max_days_old: int = 30,
) -> dict:
    """
    Let the LLM decide to call the Adzuna jobs tool.
    Execute its tool call and return the real job results.
    """

    settings = get_settings()

    llm = ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key,
        temperature=0,
    )

    tools = [search_adzuna_jobs]
    llm_with_tools = llm.bind_tools(tools)

    messages = [
        HumanMessage(
            content=(
                "Find real job postings using the available jobs search tool. "
                "You must call the search tool for this request. "
                "Do not invent or summarize job postings.\n\n"
                f"Role/query: {query}\n"
                f"Location: {location}\n"
                f"Country: {country}\n"
                f"Employment type: {employment_type}\n"
                f"Page: {page}\n"
                f"Results per page: {results_per_page}\n"
                f"Maximum posting age: {max_days_old} days."
            )
        )
    ]

    response = await llm_with_tools.ainvoke(messages)

    if not response.tool_calls:
        raise RuntimeError(
            "The model did not call the Adzuna search tool."
        )

    tool_results = []

    for tool_call in response.tool_calls:
        if tool_call["name"] != search_adzuna_jobs.name:
            continue

        # Enforce the request's search parameters.
        # The model chooses to use the tool; the application
        # constrains the arguments to the approved search.
        args = tool_call["args"]

        # Validate required arguments.
        if not args.get("query") or not args.get("location"):
            raise RuntimeError(
                "The model supplied incomplete Adzuna search arguments."
            )

        # Apply safe application-level defaults and limits.
        args.setdefault("country", country)
        args.setdefault("employment_type", employment_type)
        args.setdefault("page", page)
        args.setdefault("results_per_page", results_per_page)
        args.setdefault("max_days_old", max_days_old)

        args["results_per_page"] = min(
            max(int(args["results_per_page"]), 1), 50
        )



        result = await search_adzuna_jobs.ainvoke(args)
        tool_results.append(result)

        messages.append(response)
        messages.append(
            ToolMessage(
                content=json.dumps(result, default=str),
                tool_call_id=tool_call["id"],
            )
        )

    if not tool_results:
        raise RuntimeError(
            "The model did not request the Adzuna search tool."
        )

    return tool_results[0]
