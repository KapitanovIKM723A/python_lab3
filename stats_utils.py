import statistics
from typing import List, Dict, Union, Any, Optional

ValuesList = List[Union[int, float]]
TimestampsList = List[str]
ResultsDict = Dict[str, Any]
DataDict = Dict[str, Union[int, float]]

def get_average(values: ValuesList) -> Optional[float]:
    """Повертає середнє значення списку, округлене до 2 знаків."""
    return round(statistics.mean(values), 2) if values else None

def get_min(values: ValuesList) -> Optional[float]:
    """Повертає мінімальне значення."""
    return min(values) if values else None

def get_max(values: ValuesList) -> Optional[float]:
    """Повертає максимальне значення."""
    return max(values) if values else None

def get_median(values: ValuesList) -> Optional[float]:
    """Повертає медіану, округлену до 2 знаків."""
    return round(statistics.median(values), 2) if values else None

def detect_jumps(values: ValuesList, timestamps: TimestampsList, threshold: Union[int, float]) -> TimestampsList:
    """
    Виявляє різкі перепади між сусідніми значеннями.
    Повертає список часових міток, де відбувся перепад.
    """
    jumps = []
    for i in range(1, len(values)):
        if abs(values[i] - values[i - 1]) > threshold:
            jumps.append(timestamps[i])
    return jumps

def print_table(parameter_name: str, data_dict: DataDict):
    """Виводить таблицю з показниками певного параметра (у форматі псевдографіки)."""
    
    max_value_len = max(len(str(value)) for value in data_dict.values()) if data_dict else len(parameter_name)
    value_width = max(max_value_len, len(parameter_name), 11)
    
    ts_width = 20
    
    line = "+" + "-" * (ts_width + 2) + "+" + "-" * (value_width + 2) + "+"
    
    print(f"\nПоказники для параметра: **{parameter_name}**")
    print(line)
    print(f"| {'Timestamp':<{ts_width}} | {parameter_name:<{value_width}} |")
    print(line)
    
    for timestamp, value in data_dict.items():
        print(f"| {timestamp:<{ts_width}} | {value:<{value_width}} |")
    
    print(line)

def print_results(results: ResultsDict):
    """
    Додаткова функція для виводу результатів обчислення характеристик
    по кожному показнику (покращення).
    """
    print("\n## 📊 Результати Обчислень (results.json)")
    for param, stats in results.items():
        print(f"\n**--- {param.capitalize()} ---**")
        for stat_name, result in stats.items():
            if isinstance(result, list) and stat_name == "jumps":
                jump_info = ", ".join(result) if result else "Не виявлено"
                print(f"  * **{stat_name.capitalize()}:** {jump_info}")
            else:
                print(f"  * **{stat_name.capitalize()}:** {result}")