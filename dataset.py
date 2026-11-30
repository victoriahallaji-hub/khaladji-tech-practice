"""
Задание 1. Подготовка данных к работе.

При импорте модуль только загружает dataset.csv в глобальную переменную df
(никакого вывода не производится).
При прямом запуске (python dataset.py) модуль формирует отчёт о датасете,
выводит его в консоль и одновременно записывает в файл report.txt (UTF-8).

Студент: Халаджи В. В., студ. ID 70227160, вариант 21 (буква «Х»).
"""
import io
import os

import pandas as pd

# Папка, в которой лежит этот файл: датасет и отчёт ищутся/создаются рядом с ним,
# поэтому программа работает при запуске из любой текущей папки.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, 'dataset.csv')
REPORT_PATH = os.path.join(BASE_DIR, 'report.txt')

# Категориальные колонки: значения выбираются из фиксированного набора,
# складывать их между собой бессмысленно (тональность, лад, размер такта).
CATEGORICAL_COLS = ['key', 'mode', 'time_signature']

# Счётные (числовые) колонки: над ними имеют смысл арифметические операции.
NUMERIC_COLS = ['danceability', 'energy', 'loudness', 'speechiness',
                'acousticness', 'valence', 'tempo', 'duration_ms']

# Загрузка датасета при импорте модуля (глобальная переменная df).
df = pd.read_csv(CSV_PATH)


def print_report():
    """Формирует отчёт, выводит его в консоль и записывает в report.txt."""
    output = io.StringIO()

    def p(text=''):
        """Печатает строку в консоль и дублирует её в буфер отчёта."""
        print(text)
        print(text, file=output)

    # 1. Размер датасета (строки, столбцы)
    p(str(df.shape))

    # 2. Типы данных колонок (df.info пишет сразу в буфер)
    buf = io.StringIO()
    df.info(buf=buf)
    p(buf.getvalue())

    # 3. Количество незаполненных ячеек по каждой колонке
    p(df.isnull().sum().to_string())

    # 4. Статистика по счётным колонкам: среднее, медиана, отклонение
    p()
    p('Колонка>\tсреднее\tмедиана\tотклонение')
    for col in NUMERIC_COLS:
        mean = df[col].mean()
        median = df[col].median()
        std = df[col].std()
        p(f'{col}>\t{mean:.2f};\t{median:.2f};\t{std:.2f}')

    # 5. Частотное распределение категориальных колонок:
    #    уникальное значение и сколько раз оно встречается
    p()
    for col in CATEGORICAL_COLS:
        p(df[col].value_counts().to_string(name=True, dtype=True))
        p()

    # Запись всего накопленного отчёта в файл
    with open(REPORT_PATH, 'w', encoding='utf-8') as f:
        f.write(output.getvalue())
    print('Отчёт сохранён в файл: report.txt')


if __name__ == '__main__':
    print_report()
