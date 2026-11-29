# agent/docs_server.py — Лаб. 5: MCP-сервер документации WordMaster

import re
from pathlib import Path

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from rag import DOCS_DIR, WORKSPACE, keyword_search_docs


mcp = MCPServer("docs", version="0.1.0")
NOTES_DIR = WORKSPACE / "notes"
READ_LIMIT = 4000


def safe_path(base: Path, name: str) -> Path:
    """Возвращает путь внутри разрешённой папки."""
    root = base.resolve()
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ToolError("Выход за пределы разрешённой папки запрещён")
    return path


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def search_docs(query: str, limit: int = 3) -> str:
    """Ищет по ключевым словам в документации WordMaster.

    Возвращает до limit фрагментов с именами файлов. Допустимый limit — от 1 до 5.
    """
    return keyword_search_docs(query, limit)


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def read_doc(name: str) -> str:
    """Читает до 4000 символов из файла .md или .txt в документации WordMaster."""
    path = safe_path(DOCS_DIR, name)
    if path.suffix.lower() not in {".md", ".txt"} or not path.is_file():
        raise ToolError("Документ не найден. Укажи имя файла .md или .txt из docs/")

    try:
        with path.open(encoding="utf-8") as doc:
            return doc.read(READ_LIMIT)
    except (OSError, UnicodeError) as exc:
        raise ToolError("Не удалось прочитать документ в кодировке UTF-8") from exc


@mcp.tool(annotations=ToolAnnotations(destructive_hint=False))
def add_note(title: str, text: str) -> str:
    """Создаёт новую Markdown-заметку в notes/. Заголовок указывается без расширения."""
    title = title.strip()
    if not re.fullmatch(r"[\w -]{1,80}", title):
        raise ToolError("В заголовке допустимы 1–80 букв, цифр, пробелов, дефисов и подчёркиваний")
    if not text.strip():
        raise ToolError("Текст заметки пуст")

    filename = f"{title}.md"
    if Path(filename).is_reserved():
        raise ToolError("Это имя файла зарезервировано системой")

    if NOTES_DIR.resolve() != WORKSPACE.resolve() / "notes":
        raise ToolError("Папка notes перенаправлена в другое место")

    path = safe_path(NOTES_DIR, filename)
    try:
        NOTES_DIR.mkdir(exist_ok=True)
        with path.open("x", encoding="utf-8") as note:
            note.write(text)
    except FileExistsError as exc:
        raise ToolError("Заметка с таким заголовком уже существует") from exc
    except OSError as exc:
        raise ToolError("Не удалось сохранить заметку") from exc

    return f"Заметка сохранена: notes/{filename}"


if __name__ == "__main__":
    mcp.run()