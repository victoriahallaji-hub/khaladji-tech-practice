"""
Задание 2. Первичная визуализация данных: точечная диаграмма.

Слева — кнопки выбора колонки для оси Y, снизу — для оси X (только счётные
колонки). По центру — график matplotlib, показанный в окне tkinter.
Кнопка «Сохранить» записывает текущий график в файл graphHH_MM_SS.png.

Студ. ID 70227160: рекурсивная сумма цифр 7+0+2+2+7+1+6+0 = 25 -> 2+5 = 7,
значению 7 соответствует маркер '*' (звёздочка).
"""
import datetime
import os
import tkinter as tk

import matplotlib
matplotlib.use('Agg')  # рисуем «в памяти», без собственного окна matplotlib
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
from PIL import Image, ImageTk

import dataset

MARKER = '*'
MARKER_COLOR = 'steelblue'
NUMERIC_COLS = dataset.NUMERIC_COLS


class ScatterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Точечная диаграмма')
        self.resizable(False, False)

        # Текущие колонки осей
        self.x_col = tk.StringVar(value=NUMERIC_COLS[0])
        self.y_col = tk.StringVar(value=NUMERIC_COLS[1])
        self.x_buttons = {}
        self.y_buttons = {}

        self._build_ui()
        self._update_plot()

    # ---------------------------------------------------------------- UI
    def _build_ui(self):
        # Левая панель — выбор колонки для оси Y
        left = tk.Frame(self, padx=4, pady=4)
        left.grid(row=0, column=0, sticky='ns')
        tk.Label(left, text='Ось Y', font=('Arial', 9, 'bold')).pack(pady=(0, 4))
        for col in NUMERIC_COLS:
            b = tk.Button(left, text=col, width=14,
                          command=lambda c=col: self._set_y(c))
            b.pack(pady=2)
            self.y_buttons[col] = b

        # Область вывода графика (картинка внутри Label)
        self.canvas_label = tk.Label(self, bd=0)
        self.canvas_label.grid(row=0, column=1, padx=4, pady=4)

        # Нижняя панель — выбор колонки для оси X
        bottom = tk.Frame(self, padx=4, pady=4)
        bottom.grid(row=1, column=1, sticky='ew')
        tk.Label(bottom, text='Ось X:', font=('Arial', 9, 'bold')).pack(side='left', padx=(0, 6))
        for col in NUMERIC_COLS:
            b = tk.Button(bottom, text=col, width=12,
                          command=lambda c=col: self._set_x(c))
            b.pack(side='left', padx=2)
            self.x_buttons[col] = b

        # Кнопка сохранения в левом нижнем углу
        tk.Button(self, text='Сохранить', command=self._save)\
            .grid(row=1, column=0, pady=4)

        # Строка состояния
        self.status = tk.Label(self, anchor='w', fg='gray25')
        self.status.grid(row=2, column=0, columnspan=2, sticky='ew', padx=6)

    def _highlight_buttons(self):
        """Выбранные колонки показываются «утопленными» кнопками."""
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

    # -------------------------------------------------- построение графика
    def _make_figure(self):
        """Строит фигуру matplotlib по выбранным колонкам датасета."""
        x_col, y_col = self.x_col.get(), self.y_col.get()
        fig, ax = plt.subplots(figsize=(6, 5), dpi=96)
        ax.scatter(dataset.df[x_col], dataset.df[y_col],
                   marker=MARKER, s=80, color=MARKER_COLOR, alpha=0.8)
        ax.set_xlabel(x_col)
        ax.set_ylabel(y_col)
        ax.set_title(f'{y_col} vs {x_col}')
        ax.grid(alpha=0.3)
        fig.tight_layout()
        return fig

    @staticmethod
    def _figure_to_image(fig):
        """Отрисовывает фигуру в памяти и возвращает картинку PIL."""
        agg = FigureCanvasAgg(fig)
        agg.draw()
        w, h = agg.get_width_height()
        img = Image.frombuffer('RGBA', (w, h), agg.buffer_rgba(), 'raw', 'RGBA', 0, 1)
        return img.convert('RGB')

    def _update_plot(self):
        """Перестраивает график и выводит его в интерфейс."""
        fig = self._make_figure()
        img = self._figure_to_image(fig)
        plt.close(fig)
        self._tk_img = ImageTk.PhotoImage(img)  # ссылка хранится, чтобы картинку не удалил сборщик мусора
        self.canvas_label.configure(image=self._tk_img)
        self._highlight_buttons()
        self.status.configure(text=f'X: {self.x_col.get()}   Y: {self.y_col.get()}')

    # ----------------------------------------------------------- сохранение
    def _save(self):
        """Сохраняет текущий график в файл graphHH_MM_SS.png."""
        fname = datetime.datetime.now().strftime('graph%H_%M_%S.png')
        path = os.path.join(dataset.BASE_DIR, fname)
        fig = self._make_figure()
        fig.savefig(path, dpi=96)
        plt.close(fig)
        self.status.configure(text=f'График сохранён: {fname}')
        print(f'График сохранён: {fname}')


if __name__ == '__main__':
    app = ScatterApp()
    app.mainloop()
