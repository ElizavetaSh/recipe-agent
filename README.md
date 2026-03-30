# Recipe Manager Agent

CLI AI-агент для управления cookbook'ом с помощью LangGraph и SQLite.

## Возможности

- Создание коллекций рецептов
- Создание рецептов внутри коллекций
- Добавление ингредиентов
- Добавление шагов приготовления
- Редактирование шагов
- Просмотр полного рецепта
- Работа на естественном языке через CLI

## Требования

- Python 3.11+
- OPENAI_API_KEY

## Установка

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Создай `.env` или экспортируй переменную окружения:

```bash
export OPENAI_API_KEY=your_key_here
```

## Запуск

```bash
python main.py
```

## Примеры команд

```text
Create collection Italian Cuisine
Add a recipe Carbonara to collection 1, 2 servings, 25 minutes
Add ingredients to recipe 1: spaghetti, guanciale, eggs, pecorino romano, black pepper
Add steps to recipe 1: boil water, cook pasta, fry guanciale, mix eggs and cheese, combine everything
Show full recipe 1
List collections
List recipes in collection 1
Edit step 2 in recipe 1: fry guanciale until crispy
```

## Архитектура

- `db/models.py` — SQLite schema and connection
- `tools/` — tool functions for cookbook operations
- `agent/graph.py` — LangGraph agent workflow
- `main.py` — CLI entrypoint