
import json
import os
import uuid
from pathlib import Path

import chromadb
import ollama
from dotenv import load_dotenv
from fastmcp import FastMCP

# Загружаем настройки из .env
BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

# Пути и параметры
MEMORY_PATH = BASE_DIR / os.getenv(
    "MEMORY_PATH", "memory/memory.json"
)

CHROMA_PATH = BASE_DIR / "chroma_data"
COLLECTION_NAME = os.getenv(
    "CHROMA_COLLECTION", "knowledge_base"
)

OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL", "nomic-embed-text"
)
OLLAMA_BASE_URL = os.getenv(
    "OLLAMA_BASE_URL", "http://localhost:11434"
)

# Создаём необходимые директории
MEMORY_PATH.parent.mkdir(parents=True, exist_ok=True)
CHROMA_PATH.mkdir(parents=True, exist_ok=True)

# Подключаем локальную ChromaDB
chroma_client = chromadb.PersistentClient(
    path=str(CHROMA_PATH)
)

collection = chroma_client.get_or_create_collection(
    name=COLLECTION_NAME
)

# Подключаем Ollama
ollama_client = ollama.Client(
    host=OLLAMA_BASE_URL,
    trust_env=False
)

# Создаём MCP-сервер
mcp = FastMCP("LangFlow Knowledge Assistant")


def load_memory():
    """Загружает профиль пользователя."""
    if not MEMORY_PATH.exists():
        return {}

    try:
        with open(MEMORY_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return {}


def save_memory(data):
    """Сохраняет профиль пользователя."""
    with open(MEMORY_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


@mcp.tool()
def get_user_profile() -> dict:
    """Возвращает сохранённые факты о пользователе."""
    return load_memory()


@mcp.tool()
def save_user_fact(key: str, value: str) -> str:
    """Сохраняет факт о пользователе в долгосрочную память."""
    memory = load_memory()
    memory[key] = value
    save_memory(memory)

    return f"Факт сохранён: {key} = {value}"


@mcp.tool()
def search_knowledge(query: str, n_results: int = 5) -> list:
    """Ищет релевантную информацию в базе знаний."""

    if not query or not query.strip():
        return []

    total = collection.count()

    if total == 0:
        return []

    response = ollama_client.embed(
        model=EMBEDDING_MODEL,
        input=query
    )

    embedding = response.embeddings[0]

    results = collection.query(
        query_embeddings=[embedding],
        n_results=min(max(1, n_results), total),
        include=["documents", "metadatas", "distances"]
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    ids = results.get("ids", [[]])[0]

    return [
        {
            "id": doc_id,
            "text": document,
            "metadata": metadata,
            "distance": distance
        }
        for doc_id, document, metadata, distance
        in zip(ids, documents, metadatas, distances)
    ]


@mcp.tool()
def add_knowledge(text: str, source: str = "manual") -> str:
    """Добавляет текст в долгосрочную базу знаний."""

    if not text or not text.strip():
        return "Ошибка: текст пустой."

    response = ollama_client.embed(
        model=EMBEDDING_MODEL,
        input=text
    )

    embedding = response.embeddings[0]
    document_id = str(uuid.uuid4())

    collection.add(
        ids=[document_id],
        documents=[text],
        embeddings=[embedding],
        metadatas=[{"source": source}]
    )

    return (
        f"Документ успешно добавлен. "
        f"ID: {document_id}. "
        f"Всего документов: {collection.count()}"
    )


@mcp.tool()
def summarize_text(text: str) -> str:
    """Создаёт краткое содержание текста с помощью Ollama."""
    response = ollama_client.chat(
        model=OLLAMA_MODEL,
        messages=[
            {
                "role": "system",
                "content": "Сделай краткое и информативное резюме текста."
            },
            {
                "role": "user",
                "content": text
            }
        ]
    )

    return response.message.content


if __name__ == "__main__":
    mcp.run(
        transport="http",
        host=os.getenv("MCP_HOST", "127.0.0.1"),
        port=int(os.getenv("MCP_PORT", "8001"))
    )
