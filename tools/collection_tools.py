from __future__ import annotations

from langchain_core.tools import tool

from db.models import get_conn


@tool
def create_collection(name: str, description: str = "") -> str:
    """Create a recipe collection."""
    try:
        with get_conn() as conn:
            cur = conn.execute(
                "INSERT INTO collections(name, description) VALUES (?, ?)",
                (name.strip(), description.strip()),
            )
            collection_id = cur.lastrowid
        return f"Collection created: id={collection_id}, name='{name}'."
    except Exception as e:
        return f"Failed to create collection: {e}"


@tool
def list_collections() -> str:
    """List all recipe collections."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, name, description FROM collections ORDER BY name"
        ).fetchall()

    if not rows:
        return "No collections found."

    lines = []
    for row in rows:
        desc = f" — {row['description']}" if row["description"] else ""
        lines.append(f"{row['id']}. {row['name']}{desc}")
    return "\n".join(lines)


@tool
def get_collection_id_by_name(name: str) -> str:
    """Get collection id by collection name."""
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, name FROM collections WHERE lower(name) = lower(?)",
            (name.strip(),),
        ).fetchone()

    if not row:
        return f"Collection '{name}' not found."

    return f"Collection '{row['name']}' has id={row['id']}."