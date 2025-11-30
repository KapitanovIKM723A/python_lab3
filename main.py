import csv
import json
import configparser
import sys
import stats_utils as su

THRESHOLDS = {
    "temperature": 7,  # °C
    "humidity": 20,    # %
    "pressure": 5000   # Па
}

def read_csv(filename: str) -> dict:
    """Зчитує дані з CSV і повертає словник з показниками."""
    data = {"temperature": {}, "humidity": {}, "pressure": {}}
    
    try:
        with open(filename, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames
            
            if not all(col in headers for col in ["timestamp", "temperature", "humidity", "pressure"]):
                 raise ValueError("CSV-файл не містить необхідних заголовків: timestamp, temperature, humidity, pressure.")

            for row in reader:
                try:
                    timestamp = row["timestamp"]
                    data["temperature"][timestamp] = float(row["temperature"])
                    data["humidity"][timestamp] = float(row["humidity"])
                    data["pressure"][timestamp] = float(row["pressure"])
                except ValueError as e:
                    print(f"Помилка формату даних у рядку: {row} -> {e}")
                    continue
                except KeyError as e:
                    print(f"Помилка: Відсутній ключ {e} в рядку: {row}")
                    continue

    except FileNotFoundError:
        print(f"Помилка: Файл {filename} не знайдено.")
        sys.exit(1)
    except Exception as e:
        print(f"Виникла непередбачена помилка при читанні CSV: {e}")
        sys.exit(1)
        
    return data

def read_config(filename: str) -> dict:
    """Зчитує файл конфігурації INI."""
    config = configparser.ConfigParser()
    settings = {}
    
    try:
        read_files = config.read(filename, encoding='utf-8')
        if not read_files:
            raise FileNotFoundError(f"Файл конфігурації {filename} не знайдено або не вдалося прочитати.")
            
        for section in config.sections():
            if "stats" in config[section]:

                stats_list = [x.strip() for x in config[section]["stats"].split(",")]
                settings[section] = stats_list
            else:
                print(f"Попередження: У секції [{section}] відсутній параметр 'stats'. Секція буде проігнорована.")
                
    except FileNotFoundError as e:
        print(f"Помилка: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Виникла помилка при читанні конфігурації: {e}")
        sys.exit(1)
        
    return settings

def save_results_json(filename: str, results: dict):
    """Зберігає результати обчислень у файл JSON."""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Помилка при збереженні результатів у JSON: {e}")
        sys.exit(1)

def main():
    print("--- 🏠 Запуск аналізу мікроклімату 'розумного будинку' ---")

    data = read_csv("data.csv")
    print("✅ Дані з data.csv успішно зчитано.")

    config = read_config("config.ini")
    print("✅ Налаштування з config.ini успішно зчитано.")
    
    results = {}

    for param, values_dict in data.items():
        if not values_dict:
            print(f"Попередження: Немає даних для параметра '{param}', пропускаємо обробку.")
            continue
            
        timestamps = list(values_dict.keys())
        values = list(values_dict.values())
        
        su.print_table(param, values_dict)

        results[param] = {}

        if param in config:
            for stat in config[param]:
                if stat == "average":
                    results[param]["average"] = su.get_average(values)
                elif stat == "min":
                    results[param]["min"] = su.get_min(values)
                elif stat == "max":
                    results[param]["max"] = su.get_max(values)
                elif stat == "median":
                    results[param]["median"] = su.get_median(values)
                elif stat == "jumps":
                    threshold = THRESHOLDS.get(param) 
                    if threshold is not None:
                        results[param]["jumps"] = su.detect_jumps(values, timestamps, threshold)
                    else:
                        print(f"Попередження: Не знайдено порогу для стрибків для '{param}'. 'jumps' пропущено.")
                else:
                    print(f"Попередження: Невідома характеристика '{stat}' для '{param}' пропущена.")
        else:
            print(f"Попередження: Параметр '{param}' відсутній у config.ini. Розрахунки пропущено.")

    su.print_results(results)

    save_results_json("results.json", results)

    print("\n✅ Результати обчислень успішно збережено у файлі **results.json**")
    print("--- ✅ Завершення роботи програми ---")

if __name__ == "__main__":
    main()