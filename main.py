from src.clean_data import (
    clean_business_data,
    clean_population_data,
    clean_income_data,
    clean_unemployment_data
)
from src.process_data import process_data
from src.visualize import create_map

# Цвета для терминала
class bcolors:
    HEADER = '\033[95m'
    OKGREEN = '\033[92m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'

def main():
    print("📥 Загрузка данных...")
    business = clean_business_data()
    population = clean_population_data()
    income = clean_income_data()
    unemployment = clean_unemployment_data()

    print(f"{bcolors.OKGREEN}✅ Загружено регионов в бизнес-данных: {len(business)}{bcolors.ENDC}")
    print(f"{bcolors.OKGREEN}✅ Загружено регионов в данных о населении: {len(population)}{bcolors.ENDC}")
    print(f"{bcolors.OKGREEN}✅ Загружено регионов в данных о доходе: {len(income)}{bcolors.ENDC}")
    print(f"{bcolors.OKGREEN}✅ Загружено регионов в данных о безработице: {len(unemployment)}{bcolors.ENDC}")
    
    if business.empty or population.empty or income.empty or unemployment.empty:
        print(f"{bcolors.FAIL}❌ Не удалось загрузить данные. Проверьте файлы в каталоге data/.{bcolors.ENDC}")
        return

    print("🔄 Обработка данных...")
    try:
        df = process_data(business, population, income, unemployment)
    except Exception as e:
        print(f"{bcolors.FAIL}❌ Ошибка при обработке данных: {e}{bcolors.ENDC}")
        return

    print("\n📊 Рейтинг регионов по бизнес-потенциалу:")
    print(df[["region", "business_count", "population", "avg_income", "unemployed"]].head(5))

    print("\n🗺️ Построение карты...")
    try:
        create_map(df)
        print(f"{bcolors.OKGREEN}✅ Карта сохранена как business_potential_map.html{bcolors.ENDC}")
    except Exception as e:
        print(f"{bcolors.FAIL}❌ Ошибка при построении карты: {e}{bcolors.ENDC}")

if __name__ == "__main__":
    main()