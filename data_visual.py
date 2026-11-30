"""
Задание 3. Улучшенная визуализация данных.

Доступны все колонки (счётные и категориальные). Тип графика выбирается
автоматически по паре выбранных колонок:
  * одна и та же счётная колонка на X и Y        -> гистограмма (10 интервалов);
  * одна и та же категориальная колонка на X и Y -> круговая диаграмма;
  * X — счётная, Y — категориальная               -> коробочная диаграмма;
  * X — категориальная, Y — любая другая          -> столбчатая диаграмма;
  * иначе                                          -> точечная диаграмма.
Гистограмма, круговая, коробочная и столбчатая диаграммы раскрашиваются
цветовой схемой, выбранной в выпадающем списке (по умолчанию 'BuGn').

Студ. ID 70227160: маркер '*'; буква фамилии «Х» -> цветовая схема 'BuGn'.
"""
import datetime
import os
import tkinter as tk
from tkinter import ttk

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
from PIL import Image, ImageTk

import dataset

MARKER = '*'
MARKER_COLOR = 'steelblue'
DEFAULT_CMAP = 'BuGn'

CMAPS = [
    'viridis', 'plasma', 'inferno', 'magma', 'cividis',
    'Greys', 'Purples', 'Blues', 'Greens', 'Oranges',
    'Reds', 'YlOrBr', 'YlOrRd', 'OrRd', 'PuRd',
    'RdPu', 'BuPu', 'GnBu', 'PuBu', 'YlGnBu',
    'PuBuGn', 'BuGn', 'YlGn', 'binary', 'gist_yarg',
    'spring', 'summer', 'autumn', 'winter',
]

NUMERIC_COLS = dataset.NUMERIC_COLS
CATEGORICAL_COLS = dataset.CATEGORICAL_COLS
ALL_COLS = NUMERIC_COLS + CATEGORICAL_COLS


def cmap_colors(cmap_name, n):
    """Возвращает n цветов, равномерно взятых из цветовой схемы.

    Берётся диапазон 0.25..1.0, чтобы первый цвет не был почти белым
    и элементы графика не сливались с фоном.
    """
    cm = plt.get_cmap(cmap_name)
    if n == 1:
        return [cm(0.75)]
    return [cm(0.25 + 0.75 * i / (n - 1)) for i in range(n)]


class VisualApp(tk.Tk):
    WINDOW_TITLE = 'Расширенная визуализация данных'

    def __init__(self):
        super().__init__()
        self.title(self.WINDOW_TITLE)
        self.resizable(False, False)

        self.x_col = tk.StringVar(value=ALL_COLS[0])
        self.y_col = tk.StringVar(value=ALL_COLS[1])
        self.cmap_var = tk.StringVar(value=DEFAULT_CMAP)
        self.x_buttons = {}
        self.y_buttons = {}

        self._build_ui()
        self._update_plot()

    # ---------------------------------------------------------------- UI
    def _build_ui(self):
        # Верхняя панель — выпадающий список цветовых схем
        self.top = tk.Frame(self, padx=6, pady=4)
        self.top.grid(row=0, column=0, columnspan=2, sticky='ew')
        tk.Label(self.top, text='Цветовая схема:',
                 font=('Arial', 9, 'bold')).pack(side='left')
        cb = ttk.Combobox(self.top, textvariable=self.cmap_var,
                          values=CMAPS, width=12, state='readonly')
        cb.pack(side='left', padx=6)
        cb.bind('<<ComboboxSelected>>', lambda e: self._on_cmap_change())

        # Левая панель — выбор колонки для оси Y (счётные, затем категориальные)
        left = tk.Frame(self, padx=4, pady=4)
        left.grid(row=1, column=0, sticky='ns')
        tk.Label(left, text='Ось Y', font=('Arial', 9, 'bold')).pack(pady=(0, 4))
        for col in ALL_COLS:
            b = tk.Button(left, text=col, width=14,
                          command=lambda c=col: self._set_y(c))
            b.pack(pady=2)
            self.y_buttons[col] = b

        # Область вывода графика
        self.canvas_widget = tk.Label(self, bd=0, highlightthickness=0)
        self.canvas_widget.grid(row=1, column=1, padx=4, pady=4)

        # Нижняя панель — выбор колонки для оси X (в два ряда)
        bottom = tk.Frame(self, padx=4, pady=4)
        bottom.grid(row=2, column=1, sticky='ew')
        tk.Label(bottom, text='Ось X:', font=('Arial', 9, 'bold'))\
            .grid(row=0, column=0, rowspan=2, padx=(0, 6))
        for i, col in enumerate(ALL_COLS):
            b = tk.Button(bottom, text=col, width=12,
                          command=lambda c=col: self._set_x(c))
            b.grid(row=i // 6, column=1 + i % 6, padx=2, pady=1)
            self.x_buttons[col] = b

        # Кнопка сохранения
        tk.Button(self, text='Сохранить', command=self._save)\
            .grid(row=2, column=0, pady=4)

        # Строка состояния
        self.status = tk.Label(self, anchor='w', fg='gray25')
        self.status.grid(row=3, column=0, columnspan=2, sticky='ew', padx=6)

    def _highlight_buttons(self):
        for col, b in self.x_buttons.items():
            b.configure(relief='sunken' if col == self.x_col.get() else 'raised')
        for col, b in self.y_buttons.items():
            b.configure(relief='sunken' if col == self.y_col.get() else 'raised')

    # ------------------------------------------------- смена данных графика
    def _set_x(self, col):
        self.x_col.set(col)
        self._update_plot()

    def _set_y(self, col):
        self.y_col.set(col)
        self._update_plot()

    def _on_cmap_change(self):
        self._update_plot()

    # -------------------------------------------------- построение графика
    def _make_figure(self):
        """Выбирает тип графика по паре колонок и строит фигуру."""
        x_col, y_col = self.x_col.get(), self.y_col.get()
        cmap = self.cmap_var.get()
        df = dataset.df
        fig, ax = plt.subplots(figsize=(6, 5), dpi=96)

        x_is_num = x_col in NUMERIC_COLS
        y_is_num = y_col in NUMERIC_COLS

        if x_col == y_col and x_is_num:
            # Гистограмма: 10 равных интервалов, каждый столбец — свой цвет схемы
            n, bins, patches = ax.hist(df[x_col], bins=10, edgecolor='black', linewidth=0.5)
            for patch, color in zip(patches, cmap_colors(cmap, len(patches))):
                patch.set_facecolor(color)
            ax.set_xlabel(x_col)
            ax.set_ylabel('Количество треков')
            ax.set_title(f'Гистограмма: {x_col}')

        elif x_col == y_col and not x_is_num:
            # Круговая диаграмма: доля каждого значения категории
            counts = df[x_col].value_counts().sort_index()
            ax.pie(counts.values, labels=[str(k) for k in counts.index],
                   colors=cmap_colors(cmap, len(counts)), autopct='%1.1f%%',
                   startangle=90, counterclock=False,
                   wedgeprops={'edgecolor': 'white'})
            ax.axis('equal')
            ax.set_title(f'Распределение: {x_col}')

        elif x_is_num and not y_is_num:
            # Коробочная диаграмма: распределение счётной колонки X
            # отдельно для каждого значения категориальной колонки Y
            groups = df.groupby(y_col)[x_col].apply(list)
            labels = [str(k) for k in groups.index]
            try:   # matplotlib >= 3.9
                bp = ax.boxplot(groups.values, tick_labels=labels, patch_artist=True)
            except TypeError:  # более старые версии matplotlib
                bp = ax.boxplot(groups.values, labels=labels, patch_artist=True)
            for patch, color in zip(bp['boxes'], cmap_colors(cmap, len(groups))):
                patch.set_facecolor(color)
            for median in bp['medians']:
                median.set_color('black')
            ax.set_xlabel(y_col)
            ax.set_ylabel(x_col)
            ax.set_title(f'Коробочная: {x_col} по {y_col}')

        elif not x_is_num:
            # Столбчатая диаграмма: X — категориальная, Y — любая другая колонка.
            # Высота столбца — число треков в категории X (колонка Y не важна)
            counts = df[x_col].value_counts().sort_index()
            ax.bar([str(k) for k in counts.index], counts.values,
                   color=cmap_colors(cmap, len(counts)), edgecolor='black', linewidth=0.5)
            ax.set_xlabel(x_col)
            ax.set_ylabel('Количество треков')
            ax.set_title(f'Столбчатая: количество по {x_col}')

        else:
            # Точечная диаграмма (как в задании 2)
            ax.scatter(df[x_col], df[y_col], marker=MARKER, s=80,
                       color=MARKER_COLOR, alpha=0.8)
            ax.set_xlabel(x_col)
            ax.set_ylabel(y_col)
            ax.set_title(f'{y_col} vs {x_col}')
            ax.grid(alpha=0.3)

        fig.tight_layout()
        return fig

    def _render_figure(self):
        """Строит фигуру, отрисовывает её в памяти и возвращает картинку PIL."""
        fig = self._make_figure()
        agg = FigureCanvasAgg(fig)
        agg.draw()
        w, h = agg.get_width_height()
        img = Image.frombuffer('RGBA', (w, h), agg.buffer_rgba(), 'raw', 'RGBA', 0, 1)
        plt.close(fig)
        return img.convert('RGB')

    def _show_image(self, img):
        """Выводит картинку PIL в область графика."""
        self._display_img = img
        self._tk_img = ImageTk.PhotoImage(img)
        self.canvas_widget.configure(image=self._tk_img)

    def _update_plot(self):
        """Перестраивает график и выводит его в интерфейс."""
        self._show_image(self._render_figure())
        self._highlight_buttons()
        self.status.configure(
            text=f'X: {self.x_col.get()}   Y: {self.y_col.get()}   схема: {self.cmap_var.get()}')

    # ----------------------------------------------------------- сохранение
    def _save(self):
        """Сохраняет показанный график в файл graphHH_MM_SS.png."""
        fname = datetime.datetime.now().strftime('graph%H_%M_%S.png')
        path = os.path.join(dataset.BASE_DIR, fname)
        self._display_img.save(path)
        self.status.configure(text=f'График сохранён: {fname}')
        print(f'График сохранён: {fname}')


if __name__ == '__main__':
    app = VisualApp()
    app.mainloop()
