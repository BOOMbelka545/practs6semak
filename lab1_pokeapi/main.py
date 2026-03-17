from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import requests

BASE_URL = "https://pokeapi.co/api/v2/"
LIMIT = 10
OUTPUT_DIR = Path(__file__).resolve().parent / "output"


def fetch_pokemon_list(limit: int = LIMIT) -> list[dict]:
    url = f"{BASE_URL}pokemon?limit={limit}"
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    payload = response.json()
    return payload.get("results", [])


def fetch_pokemon_details(url: str) -> dict:
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    payload = response.json()

    stats_map = {item["stat"]["name"]: item["base_stat"] for item in payload.get("stats", [])}
    types = [item["type"]["name"] for item in payload.get("types", [])]

    return {
        "name": payload.get("name", ""),
        "height": payload.get("height", 0),
        "weight": payload.get("weight", 0),
        "hp": stats_map.get("hp", 0),
        "attack": stats_map.get("attack", 0),
        "defense": stats_map.get("defense", 0),
        "speed": stats_map.get("speed", 0),
        "base_experience": payload.get("base_experience", 0),
        "types": types,
    }


def collect_data(limit: int = LIMIT) -> list[dict]:
    pokemon_refs = fetch_pokemon_list(limit=limit)
    data: list[dict] = []

    for pokemon in pokemon_refs:
        details_url = pokemon.get("url")
        if not details_url:
            continue
        data.append(fetch_pokemon_details(details_url))

    return data


def save_data(data: list[dict]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_file = OUTPUT_DIR / "pokemon_data.json"
    output_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def annotate_bars(ax, bars) -> None:
    for bar in bars:
        value = bar.get_height()
        ax.annotate(
            f"{int(value)}",
            xy=(bar.get_x() + bar.get_width() / 2, value),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8,
        )


def build_charts(data: list[dict]) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    names = [item["name"] for item in data]
    heights = [item["height"] for item in data]
    weights = [item["weight"] for item in data]
    hp = [item["hp"] for item in data]
    attack = [item["attack"] for item in data]
    defense = [item["defense"] for item in data]
    speed = [item["speed"] for item in data]

    plt.style.use("ggplot")

    fig1, ax1 = plt.subplots(figsize=(11, 5))
    bars = ax1.bar(names, hp, color="#4e79a7")
    annotate_bars(ax1, bars)
    ax1.set_title("HP по каждому покемону")
    ax1.set_xlabel("Покемоны")
    ax1.set_ylabel("HP")
    ax1.tick_params(axis="x", rotation=40)
    fig1.tight_layout()
    fig1.savefig(OUTPUT_DIR / "01_bar_hp.png", dpi=150)
    plt.close(fig1)

    fig2, ax2 = plt.subplots(figsize=(8, 6))
    scatter = ax2.scatter(attack, defense, s=[w * 3 for w in weights], c=speed, cmap="viridis", alpha=0.85)
    for item in data:
        ax2.annotate(item["name"], (item["attack"], item["defense"]), fontsize=8, xytext=(5, 3), textcoords="offset points")
    cbar = fig2.colorbar(scatter)
    cbar.set_label("Скорость")
    ax2.set_title("Атака vs Защита")
    ax2.set_xlabel("Атака")
    ax2.set_ylabel("Защита")
    fig2.tight_layout()
    fig2.savefig(OUTPUT_DIR / "02_scatter_attack_defense.png", dpi=150)
    plt.close(fig2)

    fig3, ax3 = plt.subplots(figsize=(10, 5))
    ax3.plot(names, weights, marker="o", linestyle="-", linewidth=2, color="#f28e2b", label="Вес")
    ax3.plot(names, heights, marker="s", linestyle="--", linewidth=2, color="#59a14f", label="Рост")
    for i, n in enumerate(names):
        ax3.annotate(str(weights[i]), (n, weights[i]), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8)
    ax3.set_title("Сравнение веса и роста")
    ax3.set_xlabel("Покемоны")
    ax3.set_ylabel("Значение")
    ax3.legend()
    ax3.tick_params(axis="x", rotation=40)
    fig3.tight_layout()
    fig3.savefig(OUTPUT_DIR / "03_line_weight_height.png", dpi=150)
    plt.close(fig3)

    fig4, ax4 = plt.subplots(figsize=(8, 5))
    ax4.hist(speed, bins=6, color="#e15759", edgecolor="black")
    ax4.set_title("Распределение скорости")
    ax4.set_xlabel("Скорость")
    ax4.set_ylabel("Количество покемонов")
    fig4.tight_layout()
    fig4.savefig(OUTPUT_DIR / "04_hist_speed.png", dpi=150)
    plt.close(fig4)

    avg_values = {
        "HP": sum(hp) / len(hp),
        "Attack": sum(attack) / len(attack),
        "Defense": sum(defense) / len(defense),
        "Speed": sum(speed) / len(speed),
    }

    fig5, ax5 = plt.subplots(figsize=(7, 7))
    wedges, texts, autotexts = ax5.pie(
        avg_values.values(),
        labels=avg_values.keys(),
        autopct="%1.1f%%",
        startangle=90,
        wedgeprops={"edgecolor": "white"},
    )
    for t in autotexts:
        t.set_color("white")
        t.set_fontsize(10)
    ax5.set_title("Доли средних боевых характеристик")
    fig5.tight_layout()
    fig5.savefig(OUTPUT_DIR / "05_pie_avg_battle_stats.png", dpi=150)
    plt.close(fig5)


def main() -> None:
    data = collect_data(limit=LIMIT)
    if not data:
        raise RuntimeError("Не удалось получить данные по покемонам")
    save_data(data)
    build_charts(data)
    print(f"Собрано покемонов: {len(data)}")
    print(f"JSON и графики сохранены в: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
