import os
import django
import pandas as pd

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'catalog.settings')
django.setup()

from main.models import Position

def import_from_excel(file_path):
    """
    Импортирует данные из Excel файла в базу данных
    """
    try:
        # Читаем Excel файл
        df = pd.read_excel(file_path)

        # Заменяем NaN значения на пустые строкы или False
        df = df.fillna('')

        # Преобразуем float в int, а затем в строку
        if 'original_article' in df.columns:
            # Сначала преобразуем все в строку
            df['original_article'] = df['original_article'].astype(str)
            # Затем убираем .0 в конце
            df['original_article'] = df['original_article'].apply(lambda x: x[:-2] if x.endswith('.0') else x)
        
        if 'count' in df.columns:
            # Сначала преобразуем все в строку
            df['count'] = df['count'].astype(str)
            # Затем убираем .0 в конце
            df['count'] = df['count'].apply(lambda x: x[:-2] if x.endswith('.0') else x)

        if 'code_1c' in df.columns:
            # Сначала преобразуем все в строку
            df['cod_1c'] = df['cod_1c'].astype(str)
            # Затем убираем .0 в конце
            df['cod_1c'] = df['cod_1c'].apply(lambda x: x[:-2] if x.endswith('.0') else x)

        if 'article_1c' in df.columns:
            # Сначала преобразуем все в строку
            df['article_1c'] = df['article_1c'].astype(str)
            # Затем убираем .0 в конце
            df['article_1c'] = df['article_1c'].apply(lambda x: x[:-2] if x.endswith('.0') else x)

        if 'analogues' in df.columns:
            # Сначала преобразуем все в строку
            df['analogues'] = df['analogues'].astype(str)
            # Затем убираем .0 в конце
            df['analogues'] = df['analogues'].apply(lambda x: x[:-2] if x.endswith('.0') else x)
                
        # Если в колонке active есть числовые значения, преобразуем их в булевы
        if 'active' in df.columns:
            # Преобразуем 1/0 в True/False
            df['active'] = df['active'].astype(bool)
        
        # Счетчики для статистики
        created_count = 0
        updated_count = 0
        errors = []
        
        print("Начинаем импорт данных...")
        print(f"Найдено {len(df)} записей в файле")
        print(f"Колонки: {list(df.columns)}")
        
        # Проходим по каждой строке DataFrame
        for index, row in df.iterrows():
            try:
                # Создаем словарь с данными
                position_data = {
                    'brand': row.get('brand', ''),
                    'type': row.get('type', ''),
                    'model': row.get('model', ''),
                    'original_article': row.get('original_article', ''),
                    'count': row.get('count', ''),
                    'element': row.get('element', ''),
                    'code_1c': row.get('code_1c', ''),
                    'article_1c': row.get('article_1c', ''),
                    'active': row.get('active', False),
                    'analogues': row.get('analogues', ''),
                }
                
                # Создаем или обновляем запись
                position, created = Position.objects.update_or_create(
                    brand = position_data['brand'],
                    type = position_data['type'],
                    model = position_data['model'],
                    original_article=position_data['original_article'],
                    element=position_data['element'],
                    defaults=position_data
                )
                
                if created:
                    created_count += 1
                    print(f"Создана новая запись: {position_data['brand']} - {position_data['type']} - {position_data['model']} - {position_data['original_article']}")
                else:
                    updated_count += 1
                    print(f"Обновлена запись: {position_data['brand']} - {position_data['type']} - {position_data['model']} - {position_data['original_article']}")
                        
            except Exception as e:
                errors.append(f"Строка {index + 2}: {e}")
                print(f"Ошибка в строке {index + 2}: {e}")
        
        # Выводим статистику
        print("\n" + "="*50)
        print("ИМПОРТ ЗАВЕРШЕН")
        print("="*50)
        print(f"Создано новых записей: {created_count}")
        print(f"Обновлено существующих записей: {updated_count}")
        print(f"Всего обработано: {created_count + updated_count}")
        print(f"Ошибок: {len(errors)}")
        
        return created_count, updated_count, errors
        
    except Exception as e:
        print(f"Критическая ошибка при чтении файла: {e}")
        return 0, 0, [f"Ошибка чтения файла: {e}"]

if __name__ == "__main__":
    excel_file = "data.xlsx"
    
    if not os.path.exists(excel_file):
        print(f"Файл {excel_file} не найден!")
        exit(1)
    
    # Показываем превью
    df = pd.read_excel(excel_file)
    print("Превью данных:")
    print("="*80)
    print(f"Колонки: {list(df.columns)}")
    print(f"Всего строк: {len(df)}")
    print("\nПервые 3 строки:")
    print(df.head(3))
    
    # Подтверждение импорта
    confirmation = input("\nПродолжить импорт? (y/n): ")
    
    if confirmation.lower() == 'y':
        import_from_excel(excel_file)
    else:
        print("Импорт отменен.")