import pandas as pd
from pathlib import Path
from src.regions import normalize_region_name, check_unknown_regions

# ------------------------------------------
# Путь к папке с данными
# ------------------------------------------
DATA_DIR = Path(__file__).resolve().parent.parent / "data"

# ------------------------------------------
# Очистка бизнес-данных
# ------------------------------------------
def clean_business_data(file_name: str = "business_by_region.xlsx"):
    df = pd.read_excel(DATA_DIR / file_name, header=None)
    
    # Находим строку с "Кыргызская" и обрезаем до данных
    start_idx = df[df.iloc[:, 1].astype(str).str.contains("Кыргызская", case=False, na=False)].index[0]
    df = df.iloc[start_idx:].reset_index(drop=True)

    columns = ["code", "region"] + [f"col_{i}" for i in range(2, df.shape[1])]
    df.columns = columns

    # Берем только строки с заполненным названием региона
    df = df[df["region"].astype(str).str.strip() != ""]
    last_col = df.columns[-1]
    df = df[["region", last_col]].copy()
    df.columns = ["region", "business_count"]

    # Нормализация региона
    df["region"] = df["region"].apply(normalize_region_name)
    df["business_count"] = pd.to_numeric(df["business_count"], errors="coerce")
    df = df.dropna(subset=["region", "business_count"])

    # Суммируем по регионам
    return df.groupby("region", as_index=False)["business_count"].sum()

# ------------------------------------------
# Очистка данных по населению
# ------------------------------------------
def clean_population_data(file_name: str = "population_by_region.xls"):
    df = pd.read_excel(DATA_DIR / file_name, header=None)
    df.columns = ["code", "region", "population"] + list(df.columns[3:])

    df["region"] = df["region"].apply(normalize_region_name)
    df = df.dropna(subset=["region", "population"])
    df["population"] = pd.to_numeric(df["population"], errors="coerce")

    return df.groupby("region", as_index=False)["population"].sum()

# ------------------------------------------
# Очистка дохода по регионам
# ------------------------------------------
def clean_income_data(file_name: str = "income_by_region.xlsx"):
    df = pd.read_excel(DATA_DIR / file_name, header=None)
    df[1] = df[1].astype(str).str.replace("\xa0", " ").str.strip()
    df = df[df[1].astype(str) != ""]
    last_col = df.columns[-1]
    df = df[[1, last_col]]
    df.columns = ["region", "avg_income"]

    df["region"] = df["region"].apply(normalize_region_name)
    df["avg_income"] = pd.to_numeric(df["avg_income"], errors="coerce")
    df = df.dropna(subset=["region", "avg_income"])

    # Усредняем доход по регионам
    return df.groupby("region", as_index=False)["avg_income"].mean()

# ------------------------------------------
# Очистка данных по безработице
# ------------------------------------------
def clean_unemployment_data(file_name: str = "unemployment_by_region.xls"):
    df = pd.read_excel(DATA_DIR / file_name, header=None)
    df[1] = df[1].astype(str).str.replace("\xa0", " ").str.strip()
    df = df[df[1].astype(str) != ""]
    last_col = df.columns[-1]
    df = df[[1, last_col]]
    df.columns = ["region", "unemployed"]

    df["region"] = df["region"].apply(normalize_region_name)
    df["unemployed"] = pd.to_numeric(df["unemployed"], errors="coerce")
    df = df.dropna(subset=["region", "unemployed"])

    # Суммируем безработных по регионам
    return df.groupby("region", as_index=False)["unemployed"].sum()