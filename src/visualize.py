import folium
import json
from pathlib import Path
from .clean_data import normalize_region_name
import pandas as pd
import numpy as np

# Пути
GEOJSON_PATH = Path(__file__).parent.parent / "data" / "geoBoundaries-KGZ-ADM0_simplified.geojson"

# Координаты областей (примерные для меток)
REGION_COORDS = {
    "Бишкек": [42.8746, 74.5698],
    "Ош": [40.528, 72.798],
    "Иссык-Кульская область": [42.3, 77.0],
    "Нарынская область": [41.5, 75.9],
    "Джалал-Абадская область": [40.93, 73.0],
    "Таласская область": [42.52, 72.24],
    "Чуйская область": [42.8, 75.3],
    "Ошская область": [40.514, 72.816],
    "Баткенская область": [39.93, 70.55],
}

def create_map(df, output_file="business_potential_map.html"):
    """
    Строит карту Кыргызстана с метками бизнес-потенциала для всех регионов из DataFrame.
    df должно содержать столбцы:
    'region', 'potential_index', 'population', 'avg_income', 'unemployed', 'business_count',
    'business_density', 'unemployment_rate'
    """
    # Центрируем на Кыргызстан
    m = folium.Map(location=[41.5, 74.5], zoom_start=7)

    # Загружаем границы Кыргызстана
    with open(GEOJSON_PATH, "r", encoding="utf-8") as f:
        geo_data = json.load(f)

    folium.GeoJson(
        geo_data,
        name="KG Borders",
        style_function=lambda x: {"color": "red", "weight": 3, "fillOpacity": 0.0}
    ).add_to(m)

    # Добавляем метки
    for _, row in df.iterrows():
        region = normalize_region_name(row["region"])
        if region not in REGION_COORDS:
            continue

        # Проверяем, есть ли хоть один валидный показатель
        values = [
            row.get("potential_index"),
            row.get("population"),
            row.get("avg_income"),
            row.get("unemployed"),
            row.get("business_density"),
            row.get("unemployment_rate")
        ]
        if all(pd.isna(v) for v in values):
            continue  # пропускаем регион без данных

        lat, lon = REGION_COORDS[region]

        # Форматируем значения безопасно
        def fmt(val, decimals=2):
            return f"{val:.{decimals}f}" if pd.notna(val) else "N/A"

        popup_html = f"""
        <b>{region}</b><br>
        Индекс потенциала: {fmt(row.get('potential_index'))}<br>
        Население: {fmt(row.get('population'), 0)}<br>
        Средний доход: {fmt(row.get('avg_income'), 0)}<br>
        Безработица: {fmt(row.get('unemployed'), 0)}<br>
        Плотность бизнеса: {fmt(row.get('business_density'))}<br>
        Уровень безработицы (%): {fmt(row.get('unemployment_rate'))}
        """

        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(popup_html, max_width=300),
            icon=folium.Icon(color="green")
        ).add_to(m)

    m.save(output_file)
    print(f"✅ Карта сохранена как {output_file}")

    