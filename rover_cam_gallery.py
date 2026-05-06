import tkinter as tk
from tkinter import messagebox, ttk
import requests
from PIL import Image, ImageTk
from io import BytesIO


class RoverApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NASA Rover Explorer v1.22.0")
        self.root.geometry("400x300")

        tk.Label(root, text="Выберите марсоход:", font=("Arial", 14)).pack(pady=20)

        rovers = ["Curiosity", "Perseverance", "Opportunity", "Spirit"]
        for rover in rovers:
            tk.Button(root, text=rover, width=20,
                      command=lambda r=rover: self.open_camera_select(r)).pack(pady=5)

    def open_camera_select(self, rover_name):
        self.root.withdraw()
        CameraSelectWindow(self, rover_name)


class CameraSelectWindow(tk.Toplevel):
    def __init__(self, main_app, rover_name):
        super().__init__()
        self.main_app = main_app
        self.rover_name = rover_name
        self.title(f"{rover_name} - Выбор камеры")
        self.geometry("400x400")

        tk.Label(self, text=f"Камеры марсохода {rover_name}:", font=("Arial", 12)).pack(pady=10)

        cameras = ["Mastcam", "Navcam", "Front Hazcam", "Rear Hazcam"]
        for cam in cameras:
            tk.Button(self, text=cam, width=20,
                      command=lambda c=cam: self.open_gallery(c)).pack(pady=5)

        tk.Button(self, text="<< На главную", fg="red", command=self.go_home).pack(pady=20)

    def open_gallery(self, camera_name):
        self.withdraw()
        GalleryWindow(self, self.rover_name, camera_name)

    def go_home(self):
        self.destroy()
        self.main_app.root.deiconify()


class GalleryWindow(tk.Toplevel):
    def __init__(self, parent_win, rover, camera):
        super().__init__()
        self.parent_win = parent_win
        self.rover = rover
        self.camera = camera
        self.title(f"Галерея: {rover} - {camera}")
        self.geometry("800x850")

        self.items = []
        self.current_idx = 0

        filter_frame = tk.Frame(self)
        filter_frame.pack(pady=10)

        tk.Label(filter_frame, text="Год с:").grid(row=0, column=0)
        self.y_start = tk.Entry(filter_frame, width=6)
        self.y_start.insert(0, "2021")
        self.y_start.grid(row=0, column=1, padx=5)

        tk.Label(filter_frame, text="по:").grid(row=0, column=2)
        self.y_end = tk.Entry(filter_frame, width=6)
        self.y_end.insert(0, "2026")
        self.y_end.grid(row=0, column=3, padx=5)

        tk.Button(filter_frame, text="Найти", command=self.load_data).grid(row=0, column=4, padx=10)

        self.img_label = tk.Label(self)
        self.img_label.pack(expand=True)

        self.info_label = tk.Label(self, text="Настройте даты и нажмите 'Найти'", wraplength=700)
        self.info_label.pack(pady=10)

        # Кнопки
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="< Назад", command=self.prev_img).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Вперед >", command=self.next_img).pack(side=tk.LEFT, padx=10)

        tk.Button(self, text="<< Назад к камерам", command=self.go_back).pack(pady=10)

    def load_data(self):
        query = f"{self.rover} {self.camera}"
        params = {
            "q": query,
            "year_start": self.y_start.get(),
            "year_end": self.y_end.get(),
            "media_type": "image"
        }
        try:
            resp = requests.get("https://images-api.nasa.gov/search", params=params)
            if resp.status_code == 200:
                self.items = resp.json()['collection']['items']
                if not self.items:
                    messagebox.showinfo("NASA", "Фото не найдены")
                    return
                self.current_idx = 0
                self.display_current()
            else:
                messagebox.showerror("Ошибка API", f"Код {resp.status_code}")
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def display_current(self):
        item = self.items[self.current_idx]
        img_url = item['links'][0]['href']
        data = item['data'][0]

        self.info_label.config(text=f"{data.get('title')}\nДата: {data.get('date_created')[:10]}")

        res = requests.get(img_url)
        img = Image.open(BytesIO(res.content))
        img.thumbnail((650, 500))
        self.photo = ImageTk.PhotoImage(img)
        self.img_label.config(image=self.photo)

    def next_img(self):
        if self.current_idx < len(self.items) - 1:
            self.current_idx += 1
            self.display_current()

    def prev_img(self):
        if self.current_idx > 0:
            self.current_idx -= 1
            self.display_current()

    def go_back(self):
        self.destroy()
        self.parent_win.deiconify()


if __name__ == "__main__":
    root = tk.Tk()
    app = RoverApp(root)
    root.mainloop()