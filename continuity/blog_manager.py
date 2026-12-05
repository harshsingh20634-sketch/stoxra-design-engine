"""Read-only access to an explicitly provisioned Blog Manager MCP server."""
import asyncio
from urllib.parse import urlsplit

PAGE_FIELDS = ("id", "title", "slug", "primarySlug", "path", "status", "updatedAt", "publishedAt")


def public_page_metadata(result):
    if not isinstance(result, dict) or not isinstance(result.get("items"), list):
        raise ValueError("Blog Manager returned an unexpected page list")
    items = []
    for item in result["items"][:20]:
        if not isinstance(item, dict) or type(item.get("id")) is not int:
            continue
        page = {
            key: item[key][:500] for key in PAGE_FIELDS
            if isinstance(item.get(key), str)
        }
        page["id"] = item["id"]
        items.append(page)
    pagination = result.get("page")
    has_more = isinstance(pagination, dict) and pagination.get("hasMore") is True
    return {"items": items, "has_more": has_more}


def validate_connection(connection):
    url = urlsplit(connection["url"])
    if url.scheme != "https" or not url.hostname or url.username or url.password or url.fragment:
        raise ValueError("Blog Manager requires an operator-provisioned HTTPS MCP URL")
    if not isinstance(connection["token"], str) or not connection["token"]:
        raise ValueError("Blog Manager bearer token is required")


async def list_pages(connection, query, offset):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamablehttp_client

    async def request():
        async with streamablehttp_client(
            connection["url"], headers={"Authorization": "Bearer " + connection["token"]},
        ) as (reader, writer, _):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                result = await session.call_tool("list_website_pages", {
                    "limit": 20, "offset": offset, "query": query,
                })
                if result.isError:
                    raise ValueError("Blog Manager denied or failed the read")
                return public_page_metadata(result.structuredContent)

    return await asyncio.wait_for(request(), 12)
