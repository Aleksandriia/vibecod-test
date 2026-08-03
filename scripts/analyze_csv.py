import pandas as pd
import re
from pathlib import Path

def analyze_csv(csv_path):
    """Анализ review.csv на аномалии"""
    
    # Читаем CSV с разными кодировками
    try:
        df = pd.read_csv(csv_path, encoding='utf-8')
    except:
        df = pd.read_csv(csv_path, encoding='windows-1251')
    
    # Удаляем полностью пустые строки
    df = df.dropna(how='all')
    
    anomalies = []
    
    # 1. Проверка на проблемы с кодировкой (Mojibake)
    for idx, row in df.iterrows():
        if pd.notna(row['name']) and isinstance(row['name'], str):
            if 'РћРћРћ' in row['name'] or ('В«' in row['name'] and 'Р' in row['name']):
                anomalies.append({
                    'id': row['id'],
                    'type': 'Кодировка (Mojibake)',
                    'field': 'name',
                    'value': row['name'],
                    'expected': 'UTF-8 текст на русском',
                    'note': 'Текст сохранён в неправильной кодировке (вероятно, UTF-8 прочитан как Windows-1251)'
                })
    
    # 2. Проверка rating
    for idx, row in df.iterrows():
        if pd.notna(row['rating']):
            rating = row['rating']
            
            # Если это уже число (int/float)
            if isinstance(rating, (int, float)):
                if rating < 0:
                    anomalies.append({
                        'id': row['id'],
                        'type': 'Некорректный rating',
                        'field': 'rating',
                        'value': rating,
                        'expected': 'Число от 0 до 5',
                        'note': 'Отрицательное значение'
                    })
                elif rating > 5:
                    anomalies.append({
                        'id': row['id'],
                        'type': 'Некорректный rating',
                        'field': 'rating',
                        'value': rating,
                        'expected': 'Число от 0 до 5',
                        'note': 'Значение больше 5 (невозможно для 5-балльной шкалы)'
                    })
            
            # Если это строка — пробуем конвертировать в число
            elif isinstance(rating, str):
                rating_stripped = rating.strip()
                
                # Проверяем на запятую вместо точки
                if ',' in rating_stripped:
                    anomalies.append({
                        'id': row['id'],
                        'type': 'Некорректный rating',
                        'field': 'rating',
                        'value': rating,
                        'expected': 'Число с точкой (например, 4.5)',
                        'note': 'Использована запятая вместо точки'
                    })
                else:
                    # Пробуем сконвертировать в число
                    try:
                        rating_num = float(rating_stripped)
                        if rating_num < 0:
                            anomalies.append({
                                'id': row['id'],
                                'type': 'Некорректный rating',
                                'field': 'rating',
                                'value': rating,
                                'expected': 'Число от 0 до 5',
                                'note': 'Отрицательное значение'
                            })
                        elif rating_num > 5:
                            anomalies.append({
                                'id': row['id'],
                                'type': 'Некорректный rating',
                                'field': 'rating',
                                'value': rating,
                                'expected': 'Число от 0 до 5',
                                'note': 'Значение больше 5 (невозможно для 5-балльной шкалы)'
                            })
                        # Если всё ок (0-5) — не добавляем в аномалии
                    except ValueError:
                        # Не сконвертировалось — это действительно текст
                        anomalies.append({
                            'id': row['id'],
                            'type': 'Некорректный rating',
                            'field': 'rating',
                            'value': rating,
                            'expected': 'Число от 0 до 5',
                            'note': 'Текстовое значение вместо числа'
                        })
    
    # 3. Проверка reviews_count
    for idx, row in df.iterrows():
        if pd.notna(row['reviews_count']):
            count = row['reviews_count']
            
            # Если это уже число (int/float)
            if isinstance(count, (int, float)):
                if isinstance(count, float) and count != int(count):
                    anomalies.append({
                        'id': row['id'],
                        'type': 'Некорректный reviews_count',
                        'field': 'reviews_count',
                        'value': count,
                        'expected': 'Целое число',
                        'note': 'Дробное число (невозможно для количества отзывов)'
                    })
                elif count < 0:
                    anomalies.append({
                        'id': row['id'],
                        'type': 'Некорректный reviews_count',
                        'field': 'reviews_count',
                        'value': count,
                        'expected': 'Неотрицательное число',
                        'note': 'Отрицательное значение'
                    })
            
            # Если это строка — пробуем конвертировать в число
            elif isinstance(count, str):
                count_stripped = count.strip()
                
                # Проверяем, можно ли сконвертировать в число
                try:
                    count_num = float(count_stripped)
                    # Если сконвертировалось, проверяем на целое и отрицательное
                    if count_num != int(count_num):
                        anomalies.append({
                            'id': row['id'],
                            'type': 'Некорректный reviews_count',
                            'field': 'reviews_count',
                            'value': count,
                            'expected': 'Целое число',
                            'note': 'Дробное число'
                        })
                    elif count_num < 0:
                        anomalies.append({
                            'id': row['id'],
                            'type': 'Некорректный reviews_count',
                            'field': 'reviews_count',
                            'value': count,
                            'expected': 'Неотрицательное число',
                            'note': 'Отрицательное значение'
                        })
                    # Если всё ок — не добавляем в аномалии
                except ValueError:
                    # Не сконвертировалось — это действительно текст
                    anomalies.append({
                        'id': row['id'],
                        'type': 'Некорректный reviews_count',
                        'field': 'reviews_count',
                        'value': count,
                        'expected': 'Целое неотрицательное число',
                        'note': 'Текстовое значение вместо числа'
                    })
    
    # 4. Проверка city
    for idx, row in df.iterrows():
        if pd.notna(row['city']) and isinstance(row['city'], str):
            city = row['city']
            if city != city.strip():
                anomalies.append({
                    'id': row['id'],
                    'type': 'Пробелы в city',
                    'field': 'city',
                    'value': repr(city),
                    'expected': 'Название города без лишних пробелов',
                    'note': 'Лишние пробелы в начале или конце'
                })
            if city.lower() == 'moscow':
                anomalies.append({
                    'id': row['id'],
                    'type': 'Латиница в city',
                    'field': 'city',
                    'value': city,
                    'expected': 'Москва (кириллица)',
                    'note': 'Город указан на латинице'
                })
            if city == 'москва':
                anomalies.append({
                    'id': row['id'],
                    'type': 'Регистр в city',
                    'field': 'city',
                    'value': city,
                    'expected': 'Москва (с заглавной буквы)',
                    'note': 'Город указан с маленькой буквы'
                })
            if 'санкат' in city.lower():
                anomalies.append({
                    'id': row['id'],
                    'type': 'Опечатка в city',
                    'field': 'city',
                    'value': city,
                    'expected': 'Санкт-Петербург',
                    'note': 'Опечатка в названии города'
                })
    
    # 5. Проверка phone
    for idx, row in df.iterrows():
        if pd.notna(row['phone']) and isinstance(row['phone'], str) and row['phone'].strip():
            phone = row['phone'].strip()
            if re.search(r'[a-zA-Z]', phone):
                anomalies.append({
                    'id': row['id'],
                    'type': 'Некорректный phone',
                    'field': 'phone',
                    'value': phone,
                    'expected': 'Телефон в формате +7 (XXX) XXX-XX-XX',
                    'note': 'Буквы в номере телефона'
                })
            if phone.lower() in ['нет сайта', 'нет телефона', 'не указан']:
                anomalies.append({
                    'id': row['id'],
                    'type': 'Текст вместо phone',
                    'field': 'phone',
                    'value': phone,
                    'expected': 'Номер телефона',
                    'note': 'В поле телефона указан текст'
                })
    
    # 6. Проверка site
    for idx, row in df.iterrows():
        if pd.notna(row['site']) and isinstance(row['site'], str) and row['site'].strip():
            site = row['site'].strip()
            if site.lower() in ['нет сайта', 'нет', 'не указан']:
                anomalies.append({
                    'id': row['id'],
                    'type': 'Текст вместо site',
                    'field': 'site',
                    'value': site,
                    'expected': 'URL сайта',
                    'note': 'В поле сайта указан текст'
                })
            elif site.startswith('http') and not site.startswith(('http://', 'https://')):
                anomalies.append({
                    'id': row['id'],
                    'type': 'Опечатка в site',
                    'field': 'site',
                    'value': site,
                    'expected': 'Корректный URL (http:// или https://)',
                    'note': 'Опечатка в протоколе (например, htp://)'
                })
            elif site in ['https://', 'http://']:
                anomalies.append({
                    'id': row['id'],
                    'type': 'Неполный URL',
                    'field': 'site',
                    'value': site,
                    'expected': 'Полный URL сайта',
                    'note': 'Указан только протокол без домена'
                })
    
    # 7. Проверка на сдвиг колонок
    for idx, row in df.iterrows():
        if pd.notna(row['category']) and isinstance(row['category'], str):
            if row['category'] in ['Пермь', 'Москва', 'Казань', 'Уфа']:
                anomalies.append({
                    'id': row['id'],
                    'type': 'Сдвиг колонок',
                    'field': 'category',
                    'value': row['category'],
                    'expected': 'Название категории',
                    'note': 'В поле категории указан город — вероятно, сдвиг данных'
                })
    
    # 8. Проверка на дубликаты ID
    duplicates = df[df.duplicated(subset=['id'], keep=False)]
    for idx, row in duplicates.iterrows():
        anomalies.append({
            'id': row['id'],
            'type': 'Дубликат',
            'field': 'id',
            'value': row['id'],
            'expected': 'Уникальный ID',
            'note': f'Запись встречается {len(duplicates[duplicates["id"] == row["id"]])} раза'
        })
    
    # 9. Проверка на странные ID (c_900xxx)
    for idx, row in df.iterrows():
        if pd.notna(row['id']) and isinstance(row['id'], str) and row['id'].startswith('c_900'):
            anomalies.append({
                'id': row['id'],
                'type': 'Нестандартный ID',
                'field': 'id',
                'value': row['id'],
                'expected': 'ID формата c_000xxx или c_001xxx',
                'note': 'ID из другой последовательности (c_900xxx)'
            })
            # Проверка на отсутствие кавычек-ёлочек в названии
            if pd.notna(row['name']) and isinstance(row['name'], str) and '«' not in row['name']:
                anomalies.append({
                    'id': row['id'],
                    'type': 'Отсутствие кавычек-ёлочек',
                    'field': 'name',
                    'value': row['name'],
                    'expected': 'Название с кавычками-ёлочками (например, АО «Флагман Лаб»)',
                    'note': 'Название без кавычек-ёлочек'
                })
    
    # 10. Проверка на пустые строки
    empty_rows = df[df.isna().all(axis=1)]
    if len(empty_rows) > 0:
        anomalies.append({
            'id': 'N/A',
            'type': 'Пустые строки',
            'field': 'Весь файл',
            'value': f'{len(empty_rows)} строк',
            'expected': 'Все строки должны содержать данные',
            'note': 'В конце файла есть полностью пустые строки'
        })
    
    return anomalies, df

def generate_report(anomalies, df, output_path):
    """Генерация отчёта ANOMALIES.md"""
    
    report = """# Отчёт по аномалиям в review.csv

## Общая статистика
- **Всего записей**: {total_records}
- **Всего аномалий**: {total_anomalies}
- **Записей с аномалиями**: {records_with_anomalies}

## Классификация аномалий

""".format(
        total_records=len(df),
        total_anomalies=len(anomalies),
        records_with_anomalies=len(set(a['id'] for a in anomalies if a['id'] != 'N/A'))
    )
    
    # Группировка по типам
    by_type = {}
    for a in anomalies:
        if a['type'] not in by_type:
            by_type[a['type']] = []
        by_type[a['type']].append(a)
    
    for anomaly_type, items in sorted(by_type.items()):
        report += f"### {anomaly_type} ({len(items)})\n\n"
        for item in items[:10]:  # Показываем первые 10 примеров
            report += f"- **{item['id']}** (`{item['field']}`): `{item['value']}`\n"
            report += f"  - Ожидается: {item['expected']}\n"
            report += f"  - {item['note']}\n\n"
        
        if len(items) > 10:
            report += f"*... и ещё {len(items) - 10}*\n\n"
    
    report += """
## Как обнаружила

1. **Программный анализ**: написала Python-скрипт, который проверяет каждое поле на:
   - Корректность типов данных (числа, строки)
   - Диапазоны значений (rating 0-5, reviews_count >= 0)
   - Форматы (телефоны, URL)
   - Кодировку (проверка на mojibake)
   - Дубликаты ID

2. **Визуальный просмотр**: открыла CSV в текстовом редакторе и заметила:
   - Пустые строки в конце файла
   - "Кракозябры" в некоторых названиях
   - Буквы в телефоне
   - Смещение города в категорию
   - "Синтаксический мусор" - слова в столбцах с числовыми данными
   - Некорректные данные (например, отрицательные значения в рейтинге)

3. **Сравнение с JSON**: сравнила структуру с page_XXX.json и заметила:
   - Отличие в формате ID (c_900xxx)
   - Отсутствие кавычек-ёлочек в названиях
"""
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"Отчёт сохранён в {output_path}")
    print(f"Всего аномалий: {len(anomalies)}")

if __name__ == "__main__":
    csv_path = Path(__file__).parent.parent / "data" / "review.csv"
    output_path = Path(__file__).parent.parent / "ANOMALIES.md"
    
    anomalies, df = analyze_csv(csv_path)
    generate_report(anomalies, df, output_path)