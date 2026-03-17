# Лабораторная работа 1

Работа с данными по внешнему API (`https://pokeapi.co/api/v2/`) с использованием `requests` и визуализации через `matplotlib`.

## Что делает проект

- Получает список покемонов (`limit=10`)
- Для каждого покемона получает характеристики
- Собирает список словарей `data` с полями:
  - `name`
  - `height`
  - `weight`
  - `hp`
  - `attack`
  - `defense`
  - Дополнительно: `speed`, `base_experience`, `types`
- Строит 5 разных графиков с подписями и аннотациями

## Запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Результаты сохраняются в папку `output/`.
