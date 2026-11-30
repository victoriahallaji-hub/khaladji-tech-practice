Производственная практика (технологическая). Халаджи Виктория Викторовна,
студ. ID 70227160, вариант 21 (буква «Х»).

Репозиторий: https://github.com/victoriahallaji-hub/khaladji-tech-practice

Состав архива
  dataset.csv      – датасет варианта 21 (50 K-pop треков)
  dataset.py       – задание 1: загрузка датасета, отчёт в консоль и в report.txt
  report.txt       – отчёт, созданный программой dataset.py
  data_scatter.py  – задание 2: точечная диаграмма (маркер '*')
  data_visual.py   – задание 3: гистограмма / круговая / коробочная / столбчатая /
                     точечная диаграммы, цветовая схема по умолчанию BuGn
  data_draw.py     – задание 4: рисование на графике (толщина 8, цвет #16473C),
                     отмена Ctrl+Z, сохранение графика с рисунком
  requirements.txt – необходимые библиотеки

Запуск (все файлы должны лежать в одной папке)
  pip install -r requirements.txt
  python dataset.py
  python data_scatter.py
  python data_visual.py
  python data_draw.py      (использует data_visual.py)

Графики сохраняются в эту же папку под именем graphHH_MM_SS.png.
Проверено на Python 3.12–3.13, pandas 2.x, matplotlib 3.x, Pillow 10+.
