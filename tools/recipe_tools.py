from __future__ import annotations

from langchain_core.tools import tool

from db.models import get_conn


@tool
def create_recipe(
    collection_id: int,
    title: str,
    servings: int | None = None,
    prep_time_minutes: int | None = None,
    notes: str = "",
) -> str:
    """Create a recipe inside a collection."""
    try:
        with get_conn() as conn:
            exists = conn.execute(
                "SELECT id, name FROM collections WHERE id = ?",
                (collection_id,),
            ).fetchone()
            if not exists:
                return f"Collection with id={collection_id} not found."

            cur = conn.execute(
                """
                INSERT INTO recipes(collection_id, title, servings, prep_time_minutes, notes)
                VALUES (?, ?, ?, ?, ?)
                """,
                (collection_id, title.strip(), servings, prep_time_minutes, notes.strip()),
            )
            recipe_id = cur.lastrowid

        return f"Recipe created: id={recipe_id}, title='{title}', collection_id={collection_id}."
    except Exception as e:
        return f"Failed to create recipe: {e}"


@tool
def list_recipes(collection_id: int) -> str:
    """List recipes inside a collection."""
    with get_conn() as conn:
        collection = conn.execute(
            "SELECT id, name FROM collections WHERE id = ?",
            (collection_id,),
        ).fetchone()
        if not collection:
            return f"Collection with id={collection_id} not found."

        rows = conn.execute(
            """
            SELECT id, title, servings, prep_time_minutes
            FROM recipes
            WHERE collection_id = ?
            ORDER BY title
            """,
            (collection_id,),
        ).fetchall()

    if not rows:
        return f"No recipes found in collection '{collection['name']}'."

    lines = [f"Recipes in '{collection['name']}':"]
    for idx, row in enumerate(rows, start=1):
        details = []
        if row["servings"] is not None:
            details.append(f"servings={row['servings']}")
        if row["prep_time_minutes"] is not None:
            details.append(f"time={row['prep_time_minutes']} min")
        suffix = f" ({', '.join(details)})" if details else ""
        lines.append(f"{idx}. id={row['id']} — {row['title']}{suffix}")
    return "\n".join(lines)


@tool
def get_recipe_id_by_title(collection_id: int, title: str) -> str:
    """Get recipe id by title within a collection."""
    with get_conn() as conn:
        row = conn.execute(
            """
            SELECT id, title FROM recipes
            WHERE collection_id = ? AND lower(title) = lower(?)
            """,
            (collection_id, title.strip()),
        ).fetchone()

    if not row:
        return f"Recipe '{title}' not found in collection id={collection_id}."

    return f"Recipe '{row['title']}' has id={row['id']}."


@tool
def get_recipe_by_index(collection_id: int, index: int) -> str:
    """Get recipe id by its 1-based position in a collection listing."""
    if index < 1:
        return "Index must be 1 or greater."

    with get_conn() as conn:
        rows = conn.execute(
            """
            SELECT id, title
            FROM recipes
            WHERE collection_id = ?
            ORDER BY title
            """,
            (collection_id,),
        ).fetchall()

    if not rows:
        return f"No recipes found in collection id={collection_id}."

    if index > len(rows):
        return f"Recipe index {index} is out of range. Total recipes: {len(rows)}."

    row = rows[index - 1]
    return f"Recipe #{index} is '{row['title']}' with id={row['id']}."


@tool
def view_full_recipe(recipe_id: int) -> str:
    """View full recipe including metadata, ingredients, and steps."""
    with get_conn() as conn:
        recipe = conn.execute(
            """
            SELECT r.id, r.title, r.servings, r.prep_time_minutes, r.notes, c.name AS collection_name
            FROM recipes r
            JOIN collections c ON c.id = r.collection_id
            WHERE r.id = ?
            """,
            (recipe_id,),
        ).fetchone()

        if not recipe:
            return f"Recipe with id={recipe_id} not found."

        ingredients = conn.execute(
            """
            SELECT item, quantity, position
            FROM ingredients
            WHERE recipe_id = ?
            ORDER BY position, id
            """,
            (recipe_id,),
        ).fetchall()

        steps = conn.execute(
            """
            SELECT step_number, instruction
            FROM steps
            WHERE recipe_id = ?
            ORDER BY step_number, id
            """,
            (recipe_id,),
        ).fetchall()

    lines = [
        f"Recipe: {recipe['title']} (id={recipe['id']})",
        f"Collection: {recipe['collection_name']}",
    ]

    meta = []
    if recipe["servings"] is not None:
        meta.append(f"Servings: {recipe['servings']}")
    if recipe["prep_time_minutes"] is not None:
        meta.append(f"Prep time: {recipe['prep_time_minutes']} min")
    if meta:
        lines.extend(meta)

    if recipe["notes"]:
        lines.append(f"Notes: {recipe['notes']}")

    lines.append("")
    lines.append("Ingredients:")
    if ingredients:
        for ing in ingredients:
            qty = f"{ing['quantity']} " if ing["quantity"] else ""
            lines.append(f"- {qty}{ing['item']}".strip())
    else:
        lines.append("- No ingredients yet.")

    lines.append("")
    lines.append("Steps:")
    if steps:
        for step in steps:
            lines.append(f"{step['step_number']}. {step['instruction']}")
    else:
        lines.append("No steps yet.")

    return "\n".join(lines)