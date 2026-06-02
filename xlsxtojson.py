import pandas as pd
import json

# Загружаем Excel-файл
excel_path = "menu_structure.xlsx"  # Путь к вашему файлу
df = pd.read_excel(excel_path)

# Создаем пустой словарь для JSON
json_data = {}

# Обрабатываем каждую строку таблицы
for _, row in df.iterrows():
    lang = row["Язык"]
    key = row["Ключ"]
    
    # Если языка еще нет в структуре, создаем его
    if lang not in json_data:
        json_data[lang] = {}
    
    # Добавляем данные для текущего ключа
    json_data[lang][key] = {
        "text": row["Текст"],
        "buttons": row["Кнопки"].split(", ") if pd.notna(row["Кнопки"]) else [],
        "file": row["Файл"] if pd.notna(row["Файл"]) else None
    }

# Убираем пустые "file": None
for lang in json_data:
    for key in json_data[lang]:
        if json_data[lang][key]["file"] is None:
            del json_data[lang][key]["file"]

# Сохраняем JSON в файл
json_path = "questions.json"
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(json_data, f, ensure_ascii=False, indent=2)

print(f"JSON сохранен в {json_path}")
