import pandas as pd
import numpy as np
from .clean_data import normalize_region_name

def process_data(
    business: pd.DataFrame,
    population: pd.DataFrame,
    income: pd.DataFrame,
    unemployment: pd.DataFrame,
) -> pd.DataFrame:
    # Нормализуем регионы
    for df_input in [business, population, income, unemployment]:
        df_input["region"] = df_input["region"].map(normalize_region_name)

    # Группируем
    business_grouped = business.groupby("region", as_index=False).agg({"business_count": "sum"})
    population_grouped = population.groupby("region", as_index=False).agg({"population": "sum"})
    income_grouped = income.groupby("region", as_index=False).agg({"avg_income": "mean"})
    unemployment_grouped = unemployment.groupby("region", as_index=False).agg({"unemployed": "sum"})

    # Объединяем по регионам с использованием outer join, чтобы не терять регионы
    df = business_grouped.merge(population_grouped, on="region", how="outer") \
                         .merge(income_grouped, on="region", how="outer") \
                         .merge(unemployment_grouped, on="region", how="outer")

    # Заменяем отсутствующие значения на np.nan для корректных вычислений
    df["population"] = df["population"].replace(0, np.nan)
    df["avg_income"] = df["avg_income"].replace(0, np.nan)
    df["unemployed"] = df["unemployed"].replace(0, np.nan)

    # Уровень безработицы в % (только если population есть)
    df["unemployment_rate"] = df["unemployed"] / (df["population"] / 100)
    
    # Плотность бизнеса
    df["business_density"] = df["business_count"] / (df["population"] / 1000)
    
    # Индекс бизнес-потенциала (если есть необходимые значения)
    df["potential_index"] = df["avg_income"] / (df["business_density"] * df["unemployment_rate"])

    # Оставляем только те регионы, где есть хотя бы один показатель
    df = df.dropna(how="all", subset=["business_count", "population", "avg_income", "unemployed"])

    # Сортировка по индексу потенциала
    df = df.sort_values("potential_index", ascending=False).reset_index(drop=True)

    return df