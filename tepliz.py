import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import random
import threading
import time
from datetime import datetime

class SmartGreenhouseApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Умная теплица")
        self.root.geometry("900x700")
        self.root.resizable(False, False)

        # Параметры теплицы
        self.air_humidity = random.randint(40, 80)    # влажность воздуха %
        self.soil_humidity = random.randint(10, 50)   # влажность почвы %
        self.temperature = random.randint(15, 30)     # температура °C
        self.auto_watering = False                    # автополив вкл/выкл
        self.watering_active = False                  # идёт ли полив сейчас (для точек)
        self.watering_points = []                     # список точек на canvas
        self.schedule_time = None                     # время полива в формате (час, минута)
        self.schedule_check_running = True

        # Загрузка фонового изображения
        try:
            self.bg_image = Image.open("tepliza.png")
            self.bg_image = self.bg_image.resize((800, 500), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(self.bg_image)
        except:
            messagebox.showerror("Ошибка", "Не найден файл photo.png")
            self.bg_photo = None

        self.create_widgets()
        self.update_indicators()
        self.check_schedule()  # запуск проверки расписания в отдельном потоке

    def create_widgets(self):
        # Верхняя панель показателей
        self.info_frame = tk.Frame(self.root, bg="#2c3e50", padx=10, pady=10)
        self.info_frame.pack(fill=tk.X)

        self.air_label = tk.Label(self.info_frame, text=f"💧 Воздух: {self.air_humidity}%",
                                  font=("Arial", 14), bg="#2c3e50", fg="white")
        self.air_label.pack(side=tk.LEFT, padx=20)

        self.soil_label = tk.Label(self.info_frame, text=f"🌱 Почва: {self.soil_humidity}%",
                                   font=("Arial", 14), bg="#2c3e50", fg="white")
        self.soil_label.pack(side=tk.LEFT, padx=20)

        self.climate_label = tk.Label(self.info_frame, text=f"🌡️ Климат: {self.temperature}°C",
                                      font=("Arial", 14), bg="#2c3e50", fg="white")
        self.climate_label.pack(side=tk.LEFT, padx=20)

        # Канва для отображения теплицы и точек полива
        self.canvas = tk.Canvas(self.root, width=800, height=500, bg="lightgray")
        self.canvas.pack(pady=10)

        if self.bg_photo:
            self.canvas.create_image(0, 0, anchor=tk.NW, image=self.bg_photo)

        # Панель кнопок
        self.button_frame = tk.Frame(self.root, bg="#2c3e50", padx=10, pady=10)
        self.button_frame.pack(fill=tk.X)

        self.soil_btn = ttk.Button(self.button_frame, text="Почва", command=self.check_soil)
        self.soil_btn.pack(side=tk.LEFT, padx=20)

        self.auto_btn = ttk.Button(self.button_frame, text="Автополив", command=self.toggle_auto_watering)
        self.auto_btn.pack(side=tk.LEFT, padx=20)

        self.schedule_btn = ttk.Button(self.button_frame, text="Расписание", command=self.open_schedule)
        self.schedule_btn.pack(side=tk.LEFT, padx=20)

        # Статус автополива
        self.status_label = tk.Label(self.button_frame, text="Автополив: Выкл",
                                     font=("Arial", 10), bg="#2c3e50", fg="yellow")
        self.status_label.pack(side=tk.LEFT, padx=20)

        # Метка для отображения времени полива
        self.schedule_label = tk.Label(self.button_frame, text="Расписание: не установлено",
                                       font=("Arial", 10), bg="#2c3e50", fg="lightblue")
        self.schedule_label.pack(side=tk.LEFT, padx=20)

    def update_indicators(self):
        """Обновляет показатели и проверяет условия (автополив)"""
        # Имитация естественных изменений
        self.air_humidity += random.randint(-2, 2)
        self.air_humidity = max(0, min(100, self.air_humidity))
        self.soil_humidity -= random.randint(0, 1)  # почва постепенно сохнет
        self.soil_humidity = max(0, min(100, self.soil_humidity))
        self.temperature += random.randint(-1, 1)
        self.temperature = max(0, min(40, self.temperature))

        # Автополив, если включен и влажность почвы низкая
        if self.auto_watering and self.soil_humidity < 30 and not self.watering_active:
            self.start_watering()

        # Обновляем метки
        self.air_label.config(text=f"💧 Воздух: {self.air_humidity}%")
        self.soil_label.config(text=f"🌱 Почва: {self.soil_humidity}%")
        self.climate_label.config(text=f"🌡️ Климат: {self.temperature}°C")

        # Запускаем обновление через 2 секунды
        self.root.after(2000, self.update_indicators)

    def start_watering(self):
        """Включает полив (увеличивает влажность и отображает точки)"""
        if self.watering_active:
            return
        self.watering_active = True

        # Увеличиваем влажность почвы
        self.soil_humidity += random.randint(15, 25)
        self.soil_humidity = min(100, self.soil_humidity)

        # Отображаем точки полива на канве
        self.show_watering_points()

        # Через 2 секунды убираем точки и завершаем полив
        self.root.after(2000, self.stop_watering)

    def stop_watering(self):
        """Убирает точки полива"""
        for point in self.watering_points:
            self.canvas.delete(point)
        self.watering_points.clear()
        self.watering_active = False

    def show_watering_points(self):
        """Рисует случайные точки на канве (имитация полива)"""
        # Генерируем 10-20 случайных точек
        num_points = random.randint(10, 20)
        for _ in range(num_points):
            x = random.randint(50, 750)
            y = random.randint(50, 450)
            point = self.canvas.create_oval(x-3, y-3, x+3, y+3, fill="blue", outline="lightblue")
            self.watering_points.append(point)

    def check_soil(self):
        """Проверка влажности почвы (кнопка "Почва")"""
        if self.soil_humidity < 30:
            messagebox.showinfo("Проверка почвы", "Влажность почвы низкая! Включаю автополив.")
            self.start_watering()
            # Если автополив был выключен, включаем его для удобства
            if not self.auto_watering:
                self.toggle_auto_watering()
        else:
            messagebox.showinfo("Проверка почвы", f"Влажность почвы в норме: {self.soil_humidity}%")

    def toggle_auto_watering(self):
        """Вкл/выкл автополива"""
        self.auto_watering = not self.auto_watering
        if self.auto_watering:
            self.status_label.config(text="Автополив: Вкл")
        else:
            self.status_label.config(text="Автополив: Выкл")

    def open_schedule(self):
        """Открывает окно для установки расписания полива"""
        schedule_win = tk.Toplevel(self.root)
        schedule_win.title("Расписание полива")
        schedule_win.geometry("300x200")
        schedule_win.configure(bg="#2c3e50")

        tk.Label(schedule_win, text="Установите время полива:", font=("Arial", 12), bg="#2c3e50", fg="white").pack(pady=10)

        time_frame = tk.Frame(schedule_win, bg="#2c3e50")
        time_frame.pack(pady=10)

        self.hour_var = tk.StringVar(value="12")
        self.minute_var = tk.StringVar(value="00")

        hour_spin = tk.Spinbox(time_frame, from_=0, to=23, width=3, textvariable=self.hour_var, font=("Arial", 12))
        hour_spin.pack(side=tk.LEFT, padx=5)
        tk.Label(time_frame, text=":", font=("Arial", 12), bg="#2c3e50", fg="white").pack(side=tk.LEFT)
        minute_spin = tk.Spinbox(time_frame, from_=0, to=59, width=3, textvariable=self.minute_var, font=("Arial", 12))
        minute_spin.pack(side=tk.LEFT, padx=5)

        def set_schedule():
            try:
                hour = int(self.hour_var.get())
                minute = int(self.minute_var.get())
                if 0 <= hour <= 23 and 0 <= minute <= 59:
                    self.schedule_time = (hour, minute)
                    self.schedule_label.config(text=f"Расписание: {hour:02d}:{minute:02d}")
                    schedule_win.destroy()
                else:
                    messagebox.showerror("Ошибка", "Некорректное время")
            except ValueError:
                messagebox.showerror("Ошибка", "Введите целые числа")

        tk.Button(schedule_win, text="Сохранить", command=set_schedule, bg="#4caf50", fg="white").pack(pady=20)

    def check_schedule(self):
        """Фоновый поток для проверки расписания"""
        def schedule_loop():
            while self.schedule_check_running:
                if self.schedule_time is not None and self.auto_watering:
                    now = datetime.now()
                    if now.hour == self.schedule_time[0] and now.minute == self.schedule_time[1]:
                        # Проверяем, не был ли уже выполнен полив в эту минуту
                        if not hasattr(self, 'last_schedule_minute') or self.last_schedule_minute != now.minute:
                            self.last_schedule_minute = now.minute
                            # Выполняем полив
                            self.root.after(0, self.start_watering)
                time.sleep(30)  # Проверяем каждые 30 секунд

        thread = threading.Thread(target=schedule_loop, daemon=True)
        thread.start()

    def on_closing(self):
        self.schedule_check_running = False
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = SmartGreenhouseApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()