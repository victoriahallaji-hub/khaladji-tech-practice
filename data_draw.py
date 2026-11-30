"""
Задание 4. Модификация визуализаций: рисование поверх графика.

Приложение из задания 3 (класс VisualApp из data_visual.py) дополнено
инструментом ручного рисования:
  * кнопка «Рисование» включает/выключает режим (во включённом режиме кнопка
    утоплена, курсор над графиком — карандаш);
  * альтернативные способы выхода из режима: щелчок правой кнопкой мыши
    по графику и смена данных графика (кнопки осей X/Y или цветовая схема);
  * рисование — движение мыши с зажатой левой кнопкой, линия рисуется
    квадратиками выбранного цвета и размера (толщины) на прозрачном слое;
  * Ctrl+Z отменяет последнюю нарисованную линию (не во время рисования);
  * «Сохранить» записывает график вместе с рисунком в graphHH_MM_SS.png.

Студ. ID 70227160:
  рекурсивная сумма цифр = 7 - толщина кисти 7 // 2 + 5 = 8 пикселей;
  последние 6 цифр ID 227160 - R = 22, G = 71, B = 60, значит цвет #16473C.
"""
import tkinter as tk
from tkinter import colorchooser

from PIL import Image, ImageDraw

from data_visual import VisualApp

DEFAULT_THICKNESS = 7 // 2 + 5          # = 8
DEFAULT_COLOR = '#%02X%02X%02X' % (22, 71, 60)   # = '#16473C'


class DrawApp(VisualApp):
    WINDOW_TITLE = 'Рисование на графике'

    def __init__(self):
        self.draw_mode = False
        self.pen_color = DEFAULT_COLOR
        self._base_img = None        # график без рисунка
        self._draw_layer = None      # прозрачный слой с рисунком (RGBA)
        self._undo_layer = None      # копия слоя до последней линии
        self._stroke_start_layer = None
        self._last_point = None
        self._mouse_down = False
        super().__init__()

    # ---------------------------------------------------------------- UI
    def _build_ui(self):
        super()._build_ui()          # интерфейс задания 3

        # Дополнительные элементы на верхней панели
        tk.Label(self.top, text='   ').pack(side='left')
        self._draw_btn = tk.Button(self.top, text='✏ Рисование', width=12,
                                   relief='raised', bd=2, command=self._toggle_draw)
        self._draw_btn.pack(side='left', padx=4)

        tk.Label(self.top, text='Цвет:').pack(side='left', padx=(8, 0))
        self._color_btn = tk.Canvas(self.top, width=24, height=24, bg=self.pen_color,
                                    cursor='hand2', relief='ridge', bd=1)
        self._color_btn.pack(side='left', padx=4)
        self._color_btn.bind('<Button-1>', lambda e: self._choose_color())

        tk.Label(self.top, text='Толщина:').pack(side='left', padx=(8, 0))
        self._thick_var = tk.IntVar(value=DEFAULT_THICKNESS)
        tk.Spinbox(self.top, from_=1, to=30, textvariable=self._thick_var,
                   width=4).pack(side='left', padx=4)

        # События мыши на области графика
        self.canvas_widget.bind('<ButtonPress-1>', self._on_press)
        self.canvas_widget.bind('<B1-Motion>', self._on_drag)
        self.canvas_widget.bind('<ButtonRelease-1>', self._on_release)
        self.canvas_widget.bind('<Button-3>', self._exit_draw)   # правая кнопка
        self.canvas_widget.bind('<Button-2>', self._exit_draw)   # правая кнопка на macOS

        # Ctrl+Z — отмена последней линии
        self.bind('<Control-z>', self._undo)
        self.bind('<Control-Z>', self._undo)
        self.bind('<Control-Cyrillic_ya>', self._undo)



    # -------------------------------------- смена данных графика (сброс)
    def _set_x(self, col):
        self._exit_draw()
        self._clear_drawing()
        super()._set_x(col)

    def _set_y(self, col):
        self._exit_draw()
        self._clear_drawing()
        super()._set_y(col)

    def _on_cmap_change(self):
        self._exit_draw()
        self._clear_drawing()
        super()._on_cmap_change()

    def _clear_drawing(self):
        """Рисунок относится к конкретному графику — при смене графика он стирается."""
        self._draw_layer = None
        self._undo_layer = None

    # -------------------------------------------- вывод графика + рисунка
    def _update_plot(self):
        self._base_img = self._render_figure()
        if self._draw_layer is None:
            self._draw_layer = Image.new('RGBA', self._base_img.size, (0, 0, 0, 0))
        self._composite_display()
        self._highlight_buttons()
        self._show_status()

    def _composite_display(self):
        """Накладывает слой рисунка на график без перестроения matplotlib."""
        composite = self._base_img.convert('RGBA')
        composite.alpha_composite(self._draw_layer)
        self._show_image(composite.convert('RGB'))

    def _show_status(self, extra=''):
        mode = 'ВКЛ' if self.draw_mode else 'выкл'
        self.status.configure(
            text=f'X: {self.x_col.get()}   Y: {self.y_col.get()}   '
                 f'схема: {self.cmap_var.get()}   рисование: {mode}{extra}')

    # ---------------------------------------------------- режим рисования
    def _toggle_draw(self):
        if self.draw_mode:
            self._exit_draw()
        else:
            self._enter_draw()

    def _enter_draw(self):
        self.draw_mode = True
        self._draw_btn.configure(relief='sunken', bg='#cde6dd')
        self.canvas_widget.configure(cursor='pencil')
        self._show_status()

    def _exit_draw(self, event=None):
        self.draw_mode = False
        self._mouse_down = False
        self._draw_btn.configure(relief='raised', bg=self.top.cget('bg'))
        self.canvas_widget.configure(cursor='arrow')
        self._show_status()

    def _choose_color(self):
        color = colorchooser.askcolor(color=self.pen_color, title='Выбор цвета')[1]
        if color:
            self.pen_color = color
            self._color_btn.configure(bg=color)

    def _thickness(self):
        try:
            return max(1, min(30, int(self._thick_var.get())))
        except (tk.TclError, ValueError):     # в поле введено не число
            return DEFAULT_THICKNESS

    def _pen_rgba(self):
        c = self.pen_color.lstrip('#')
        return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), 255)

    # ---------------------------------------------------- рисование мышью
    def _on_press(self, event):
        if not self.draw_mode:
            return
        self._mouse_down = True
        # запоминаем слой до начала линии — по нему будет работать отмена
        self._stroke_start_layer = self._draw_layer.copy()
        self._last_point = (event.x, event.y)
        self._draw_segment(event.x, event.y)

    def _on_drag(self, event):
        if not (self.draw_mode and self._mouse_down):
            return
        self._draw_segment(event.x, event.y)

    def _on_release(self, event):
        if not (self.draw_mode and self._mouse_down):
            return
        self._mouse_down = False
        self._undo_layer = self._stroke_start_layer   # линия завершена
        self._last_point = None

    def _draw_segment(self, x, y):
        """Рисует квадратики размером t×t пикселей от предыдущей точки до (x, y).

        Квадратики ставятся в каждой точке отрезка, поэтому линия получается
        сплошной даже при быстром движении мыши.
        """
        t = self._thickness()
        fill = self._pen_rgba()
        draw = ImageDraw.Draw(self._draw_layer)
        x0, y0 = self._last_point
        steps = max(abs(x - x0), abs(y - y0), 1)
        half = t // 2
        for i in range(steps + 1):
            px = round(x0 + (x - x0) * i / steps)
            py = round(y0 + (y - y0) * i / steps)
            draw.rectangle([px - half, py - half, px - half + t - 1, py - half + t - 1], fill=fill)
        self._last_point = (x, y)
        self._composite_display()

    def _undo(self, event=None):
        """Ctrl+Z: возвращает слой к состоянию до последней линии."""
        if self._mouse_down or self._undo_layer is None:
            return
        self._draw_layer = self._undo_layer
        self._undo_layer = None                      # отменяется только одна линия
        self._composite_display()
        self._show_status('   (последняя линия отменена)')


if __name__ == '__main__':
    app = DrawApp()
    app.mainloop()
