from __future__ import annotations

from langchain_core.tools import tool

from db.models import get_conn


@tool
def add_ingredient(recipe_id: int, item: str, quantity: str = "") -> str:
    """Add a single ingredient to a recipe."""
    with get_conn() as conn:
        recipe = conn.execute(
            "SELECT id, title FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()
        if not recipe:
            return f"Recipe with id={recipe_id} not found."

        max_pos = conn.execute(
            "SELECT COALESCE(MAX(position), 0) AS max_pos FROM ingredients WHERE recipe_id = ?",
            (recipe_id,),
        ).fetchone()["max_pos"]

        conn.execute(
            """
            INSERT INTO ingredients(recipe_id, item, quantity, position)
            VALUES (?, ?, ?, ?)
            """,
            (recipe_id, item.strip(), quantity.strip(), max_pos + 1),
        )

    qty = f" ({quantity})" if quantity else ""
    return f"Ingredient added to recipe id={recipe_id}: {item}{qty}."


@tool
def add_step(recipe_id: int, instruction: str) -> str:
    """Add a single step to a recipe as the next step number."""
    with get_conn() as conn:
        recipe = conn.execute(
            "SELECT id FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()
        if not recipe:
            return f"Recipe with id={recipe_id} not found."

        max_step = conn.execute(
            "SELECT COALESCE(MAX(step_number), 0) AS max_step FROM steps WHERE recipe_id = ?",
            (recipe_id,),
        ).fetchone()["max_step"]

        step_number = max_step + 1
        conn.execute(
            """
            INSERT INTO steps(recipe_id, step_number, instruction)
            VALUES (?, ?, ?)
            """,
            (recipe_id, step_number, instruction.strip()),
        )

    return f"Step {step_number} added to recipe id={recipe_id}."


@tool
def edit_step(recipe_id: int, step_number: int, new_instruction: str) -> str:
    """Edit an existing step in a recipe by step number."""
    with get_conn() as conn:
        step = conn.execute(
            """
            SELECT id FROM steps
            WHERE recipe_id = ? AND step_number = ?
            """,
            (recipe_id, step_number),
        ).fetchone()

        if not step:
            return f"Step {step_number} not found for recipe id={recipe_id}."

        conn.execute(
            """
            UPDATE steps
            SET instruction = ?
            WHERE recipe_id = ? AND step_number = ?
            """,
            (new_instruction.strip(), recipe_id, step_number),
        )

    return f"Step {step_number} updated for recipe id={recipe_id}."


@tool
def add_steps(recipe_id: int, steps: list[str]) -> str:
    """Add multiple steps to a recipe in order."""
    if not steps:
        return "No steps provided."

    with get_conn() as conn:
        recipe = conn.execute(
            "SELECT id FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()
        if not recipe:
            return f"Recipe with id={recipe_id} not found."

        max_step = conn.execute(
            "SELECT COALESCE(MAX(step_number), 0) AS max_step FROM steps WHERE recipe_id = ?",
            (recipe_id,),
        ).fetchone()["max_step"]

        for i, instruction in enumerate(steps, start=1):
            conn.execute(
                """
                INSERT INTO steps(recipe_id, step_number, instruction)
                VALUES (?, ?, ?)
                """,
                (recipe_id, max_step + i, instruction.strip()),
            )

    return f"Added {len(steps)} steps to recipe id={recipe_id}."


@tool
def add_ingredients(recipe_id: int, ingredients: list[str]) -> str:
    """Add multiple ingredients to a recipe. Each item can be a free-text ingredient line."""
    if not ingredients:
        return "No ingredients provided."

    with get_conn() as conn:
        recipe = conn.execute(
            "SELECT id FROM recipes WHERE id = ?",
            (recipe_id,),
        ).fetchone()
        if not recipe:
            return f"Recipe with id={recipe_id} not found."

        max_pos = conn.execute(
            "SELECT COALESCE(MAX(position), 0) AS max_pos FROM ingredients WHERE recipe_id = ?",
            (recipe_id,),
        ).fetchone()["max_pos"]

        for i, ingredient in enumerate(ingredients, start=1):
            conn.execute(
                """
                INSERT INTO ingredients(recipe_id, item, quantity, position)
                VALUES (?, ?, ?, ?)
                """,
                (recipe_id, ingredient.strip(), "", max_pos + i),
            )

    return f"Added {len(ingredients)} ingredients to recipe id={recipe_id}."