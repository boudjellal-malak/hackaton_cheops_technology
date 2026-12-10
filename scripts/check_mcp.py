#!/usr/bin/env python3
"""Acceptance script for MCP server."""

import asyncio
import json
import time

from langchain_mcp_adapters.client import MultiServerMCPClient


async def main():
    c = MultiServerMCPClient({
        "ecr": {
            "transport": "streamable_http",
            "url": "http://localhost:8001/mcp",
        }
    })

    tools = await c.get_tools()
    print(f"Tools: {[t.name for t in tools]}")

    # Test search_docs
    t0 = time.perf_counter()
    result = await tools[0].ainvoke({"query": "couple de serrage bougies Sirocco S25"})
    t1 = time.perf_counter()
    print(f"\nsearch_docs time: {(t1-t0)*1000:.1f} ms")
    print(f"Result (first 500 chars): {str(result)[:500]}")

    # Test get_document by file name
    result2 = await tools[1].ainvoke({"doc_ref": "bougies_et_allumage.md"})
    print(f"\nget_document('bougies_et_allumage.md'):")
    # Result is a list of content blocks
    if isinstance(result2, list) and len(result2) > 0:
        text = result2[0].get("text", "")
        data = json.loads(text)
        print(f"  found: {data.get('found')}")
        if data.get("found"):
            print(f"  title: {data.get('title')}")
            print(f"  text length: {len(data.get('text', ''))}")
    else:
        print(f"  Unexpected result type: {type(result2)}")

    # Test get_document by title
    result3 = await tools[1].ainvoke({"doc_ref": "Remplacement des bougies"})
    print(f"\nget_document('Remplacement des bougies'):")
    if isinstance(result3, list) and len(result3) > 0:
        text = result3[0].get("text", "")
        data = json.loads(text)
        print(f"  found: {data.get('found')}")
    else:
        print(f"  Unexpected result type: {type(result3)}")

    # Test get_document not found
    result4 = await tools[1].ainvoke({"doc_ref": "nonexistent_file_xyz"})
    print(f"\nget_document('nonexistent_file_xyz'):")
    if isinstance(result4, list) and len(result4) > 0:
        text = result4[0].get("text", "")
        data = json.loads(text)
        print(f"  found: {data.get('found')}")
    else:
        print(f"  Unexpected result type: {type(result4)}")


if __name__ == "__main__":
    asyncio.run(main())