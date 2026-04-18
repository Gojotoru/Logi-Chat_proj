import socket
import threading
import base64
import io
import os
from tkinter import filedialog
from PIL import Image, ImageTk, ImageOps
import customtkinter as ctk


class ChatApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.geometry('850x600')
        self.title("Chat App")

        # --- ВСТАНОВЛЕННЯ ІКОНКИ ---
        self.set_window_icon("image_6.png")

        # Змінні
        self.sock = None
        self.avatar_b64 = ""
        self.avatar_images = []
        self.chat_images = []

        # --- БІЧНЕ МЕНЮ ---
        self.is_menu_open = False
        self.side_menu = ctk.CTkFrame(self, width=0, corner_radius=0)
        self.side_menu.place(x=0, y=0, relheight=1)

        # Створюємо напис, але не пакуємо його одразу
        self.settings_label = ctk.CTkLabel(self.side_menu, text="Налаштування", font=("Arial", 16, "bold"))

        self.ip_entry = ctk.CTkEntry(self.side_menu, placeholder_text="IP Сервера")
        self.ip_entry.insert(0, "192.168.0.105")
        self.ip_entry.pack(pady=(10, 10), padx=20, fill="x")

        self.name_entry = ctk.CTkEntry(self.side_menu, placeholder_text="Ваше ім'я")
        self.name_entry.insert(0, "Користувач")
        self.name_entry.pack(pady=10, padx=20, fill="x")

        self.conn_btn = ctk.CTkButton(self.side_menu, text="Підключитися", command=self.connect_to_server)
        self.conn_btn.pack(pady=10, padx=20, fill="x")

        ctk.CTkButton(self.side_menu, text="Змінити аватар", command=self.change_avatar).pack(pady=10, padx=20,
                                                                                              fill="x")
        ctk.CTkButton(self.side_menu, text="Надіслати фото", command=self.send_image_file).pack(pady=10, padx=20,
                                                                                                fill="x")

        self.theme_opt = ctk.CTkOptionMenu(self.side_menu, values=["Dark", "Light"],
                                           command=lambda v: ctk.set_appearance_mode(v))
        self.theme_opt.pack(side="bottom", pady=20)

        # --- ОСНОВНИЙ ЕКРАН ---
        self.menu_btn = ctk.CTkButton(self, text="▶", width=30, command=self.toggle_menu)
        self.menu_btn.place(x=10, y=10)

        self.chat_view = ctk.CTkTextbox(self, state="disabled", font=("Arial", 14))
        self.chat_view.place(x=50, y=50)

        self.input_field = ctk.CTkEntry(self, placeholder_text="Напишіть щось...")
        self.input_field.bind("<Return>", lambda e: self.send_text_message())

        self.send_btn = ctk.CTkButton(self, text="➤", width=50, command=self.send_text_message)

        # Запуск адаптивного UI
        self.update_layout()

    def set_window_icon(self, icon_name):
        try:
            base_path = os.path.dirname(os.path.abspath(__file__))
            full_path = os.path.join(base_path, icon_name)
            if os.path.exists(full_path):
                img = Image.open(full_path)
                self.app_icon = ImageTk.PhotoImage(img)
                self.wm_iconphoto(True, self.app_icon)
                self.iconphoto(False, self.app_icon)
        except:
            pass

    def toggle_menu(self):
        if self.is_menu_open:
            self.side_menu.configure(width=0)
            self.menu_btn.configure(text="▶")
            self.settings_label.pack_forget()  # Ховаємо напис
            self.is_menu_open = False
        else:
            self.side_menu.configure(width=220)
            self.menu_btn.configure(text="◀")
            # Показуємо напис зверху меню
            self.settings_label.pack(pady=(20, 10), before=self.ip_entry)
            self.is_menu_open = True

    def update_layout(self):
        try:
            w, h = self.winfo_width(), self.winfo_height()
            # Отримуємо реальну ширину меню для відступу
            menu_w = self.side_menu.winfo_width()

            # Відступ для елементів чату (мінімум 10 пікселів від меню)
            gap = menu_w + 15

            self.menu_btn.place(x=gap, y=10)
            self.chat_view.place(x=gap, y=50)
            self.chat_view.configure(width=max(w - gap - 20, 100), height=max(h - 120, 100))

            self.input_field.place(x=gap, y=h - 50)
            self.input_field.configure(width=max(w - gap - 80, 50))
            self.send_btn.place(x=w - 60, y=h - 50)
        except:
            pass
        self.after(50, self.update_layout)

    def connect_to_server(self):
        ip = self.ip_entry.get().strip()
        name = self.name_entry.get().strip()
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(10)
            self.sock.connect((ip, 8080))
            self.sock.send(f"{name}\n".encode('utf-8'))
            threading.Thread(target=self.receive_loop, daemon=True).start()
            self.display_message(f"Система: Ви в мережі як {name}")
            self.conn_btn.configure(state="disabled", text="В мережі")
        except Exception as e:
            self.display_message(f"Помилка: {e}")

    def display_message(self, text, av_b64=None, is_img=False, img_data=None):
        self.chat_view.configure(state="normal")
        if av_b64:
            try:
                raw = base64.b64decode(av_b64)
                img = Image.open(io.BytesIO(raw)).resize((32, 32))
                tk_img = ImageTk.PhotoImage(img)
                self.chat_view._textbox.image_create("end", image=tk_img)
                self.chat_view.insert("end", " ")
                self.avatar_images.append(tk_img)
            except:
                pass
        self.chat_view.insert("end", f"{text}\n")
        if is_img and img_data:
            try:
                raw = base64.b64decode(img_data)
                img = Image.open(io.BytesIO(raw))
                img.thumbnail((350, 350))
                tk_img = ImageTk.PhotoImage(img)
                self.chat_view._textbox.image_create("end", image=tk_img)
                self.chat_view.insert("end", "\n\n")
                self.chat_images.append(tk_img)
            except:
                pass
        self.chat_view.configure(state="disabled")
        self.chat_view.see("end")

    def send_text_message(self):
        msg = self.input_field.get().strip()
        if msg and self.sock:
            name = self.name_entry.get()
            packet = f"TEXT@{name}@{self.avatar_b64}@{msg}\n"
            try:
                self.sock.sendall(packet.encode('utf-8'))
                self.display_message(f"{name}: {msg}", self.avatar_b64)
                self.input_field.delete(0, 'end')
            except:
                self.display_message("Система: Зв'язок розірвано.")

    def change_avatar(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg")])
        if path:
            img = ImageOps.fit(Image.open(path).convert("RGBA"), (32, 32))
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            self.avatar_b64 = base64.b64encode(buf.getvalue()).decode()
            self.display_message("Система: Аватар встановлено!")

    def send_image_file(self):
        if not self.sock: return
        path = filedialog.askopenfilename()
        if path:
            with open(path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            name = self.name_entry.get()
            packet = f"IMAGE@{name}@{self.avatar_b64}@{b64}\n"
            self.sock.sendall(packet.encode('utf-8'))
            self.display_message(f"{name} надіслав фото:", self.avatar_b64, True, b64)

    def receive_loop(self):
        buffer = ""
        while True:
            try:
                data = self.sock.recv(1024 * 1024).decode('utf-8')
                if not data: break
                buffer += data
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    if "@" in line:
                        self.after(0, self.parse_incoming, line.strip())
            except:
                break

    def parse_incoming(self, line):
        parts = line.split("@", 3)
        if len(parts) < 4: return
        msg_type, user, av, content = parts
        if msg_type == "TEXT":
            self.display_message(f"{user}: {content}", av)
        elif msg_type == "IMAGE":
            self.display_message(f"{user} надіслав фото:", av, True, content)


if __name__ == "__main__":
    app = ChatApp()
    app.mainloop()