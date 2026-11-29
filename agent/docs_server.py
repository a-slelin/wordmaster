# agent/docs_server.py — Лаб. 5: MCP-сервер документации WordMaster

from mcp.server import MCPServer

from rag import keyword_search_docs


mcp = MCPServer("docs", version="0.1.0")


@mcp.tool()
def search_docs(query: str, limit: int = 3) -> str:
    """Ищет по ключевым словам в документации WordMaster.

    Возвращает до limit фрагментов с именами файлов. Допустимый limit — от 1 до 5.
    """
    return keyword_search_docs(query, limit)


if __name__ == "__main__":
    mcp.run()