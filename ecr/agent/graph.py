"""Agent assembly using LangChain 1.5 create_agent."""

import asyncio
import sys

from langchain.agents import create_agent
from langchain.agents.middleware import SummarizationMiddleware, ModelCallLimitMiddleware
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver

from ecr.config import get_settings
from ecr.agent.guard import citation_guard
from ecr.agent.prompts import SYSTEM_PROMPT, SUMMARY_PROMPT


async def build_agent(settings, checkpointer):
    """Build the ECR agent with MCP tools and middleware.
    
    Args:
        settings: Settings object with LLM and MCP configuration.
        checkpointer: Checkpointer for conversation memory (InMemorySaver or AsyncPostgresSaver).
    
    Returns:
        Compiled agent ready to use.
    """
    # Create LLM
    llm = ChatOpenAI(
        model=settings.llm_model,
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
        temperature=0,
        timeout=120,
        max_retries=2,
        extra_body={"chat_template_kwargs": {"enable_thinking": False}},
    )
    
    # Connect to MCP server
    client = MultiServerMCPClient({
        "ecr": {
            "transport": "streamable_http",
            "url": settings.mcp_url,
        }
    })
    
    # Get tools (keep only search_docs and get_document)
    all_tools = await client.get_tools()
    tools = [t for t in all_tools if t.name in ("search_docs", "get_document")]
    
    # Create agent with middleware
    agent = create_agent(
        llm,
        tools,
        system_prompt=SYSTEM_PROMPT,
        middleware=[
            SummarizationMiddleware(
                model=llm,
                trigger=("tokens", 12000),
                keep=("messages", 12),
                summary_prompt=SUMMARY_PROMPT,
            ),
            citation_guard,
            ModelCallLimitMiddleware(run_limit=8, exit_behavior="end"),
        ],
        checkpointer=checkpointer,
    )
    
    return agent


async def main():
    """CLI entry point for debugging."""
    if len(sys.argv) < 2:
        print("Usage: python -m ecr.agent.graph \"question\"")
        sys.exit(1)
    
    question = sys.argv[1]
    settings = get_settings()
    checkpointer = InMemorySaver()
    
    print(f"Building agent...")
    agent = await build_agent(settings, checkpointer)
    
    print(f"Question: {question}\n")
    
    result = await agent.ainvoke(
        {"messages": [{"role": "user", "content": question}]},
        config={"configurable": {"thread_id": "cli-debug"}},
    )
    
    answer = result["messages"][-1].content
    print(f"Answer:\n{answer}")


if __name__ == "__main__":
    asyncio.run(main())