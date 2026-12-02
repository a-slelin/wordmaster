# agent/docs_server.py — Лаб. 5: MCP-сервер документации WordMaster

import argparse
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


@mcp.resource("docs://index")
def docs_index() -> str:
    """Список документов WordMaster с первым заголовком каждого файла."""
    entries = []
    for file in sorted(DOCS_DIR.iterdir()):
        if file.suffix.lower() not in {".md", ".txt"} or not file.is_file():
            continue

        path = safe_path(DOCS_DIR, file.name)
        title = "(без заголовка)"
        with path.open(encoding="utf-8") as doc:
            for line in doc:
                heading = re.match(r"^#{1,6}\s+(.+)$", line.strip())
                if heading:
                    title = heading.group(1).strip()
                    break

        entries.append(f"{file.name} — {title}")

    return "\n".join(entries)


@mcp.resource("docs://files/{name}")
def doc_by_name(name: str) -> str:
    """Полный текст одного документа WordMaster по имени файла."""
    path = safe_path(DOCS_DIR, name)
    if path.suffix.lower() not in {".md", ".txt"} or not path.is_file():
        raise ValueError("Документ не найден. Укажи имя файла .md или .txt из docs/")

    return path.read_text(encoding="utf-8")


@mcp.prompt()
def answer_with_sources(question: str) -> str:
    """Подготовить ответ на вопрос по документации WordMaster со ссылками на файлы."""
    return (
        f"Вопрос пользователя: {question}\n\n"
        "Сначала вызови search_docs по этому вопросу. "
        "Отвечай только по найденным фрагментам документации WordMaster. "
        "После каждого утверждения укажи имя файла в квадратных скобках, "
        "например [security.md]. Если сведений недостаточно, прямо скажи об этом."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="MCP-сервер документации WordMaster")
    parser.add_argument(
        "--transport",
        choices=("stdio", "streamable-http"),
        default="stdio",
        help="транспорт MCP (по умолчанию stdio)",
    )
    args = parser.parse_args()

    if args.transport == "streamable-http":
        mcp.run(transport="streamable-http", host="127.0.0.1", port=8000)
    else:
        mcp.run()
