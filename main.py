import tkinter as tk
from tkinter import ttk, messagebox
import random
import string
import json
import os
from datetime import datetime

class PasswordGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Password Generator")
        self.root.geometry("800x600")
        self.root.configure(bg='#2c3e50')
        
        # Файл для истории
        self.history_file = "password_history.json"
        self.history = self.load_history()
        
        # Создание интерфейса
        self.create_widgets()
        self.display_history()
    
    def create_widgets(self):
        # Главный фрейм
        main_frame = tk.Frame(self.root, bg='#2c3e50')
        main_frame.pack(padx=20, pady=20, fill=tk.BOTH, expand=True)
        
        # Заголовок
        title = tk.Label(main_frame, text="🔐 Генератор случайных паролей", 
                        font=('Arial', 20, 'bold'), bg='#2c3e50', fg='white')
        title.pack(pady=10)
        
        # Фрейм для настроек
        settings_frame = tk.Frame(main_frame, bg='#34495e', relief=tk.RAISED, bd=2)
        settings_frame.pack(pady=10, padx=20, fill=tk.X)
        
        # Ползунок длины пароля
        tk.Label(settings_frame, text="Длина пароля:", font=('Arial', 12),
                bg='#34495e', fg='white').grid(row=0, column=0, padx=10, pady=10, sticky='w')
        
        self.length_var = tk.IntVar(value=12)
        self.length_slider = tk.Scale(settings_frame, from_=6, to=32, orient=tk.HORIZONTAL,
                                      variable=self.length_var, length=300, bg='#34495e',
                                      fg='white', troughcolor='#2c3e50')
        self.length_slider.grid(row=0, column=1, padx=10, pady=10)
        
        self.length_label = tk.Label(settings_frame, text="12", font=('Arial', 12),
                                     bg='#34495e', fg='white')
        self.length_label.grid(row=0, column=2, padx=10, pady=10)
        self.length_slider.configure(command=lambda x: self.length_label.configure(text=str(int(float(x)))))
        
        # Чекбоксы
        self.use_uppercase = tk.BooleanVar(value=True)
        self.use_lowercase = tk.BooleanVar(value=True)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_symbols = tk.BooleanVar(value=True)
        
        chk_frame = tk.Frame(settings_frame, bg='#34495e')
        chk_frame.grid(row=1, column=0, columnspan=3, pady=10)
        
        tk.Checkbutton(chk_frame, text="Заглавные буквы (A-Z)", variable=self.use_uppercase,
                      bg='#34495e', fg='white', selectcolor='#34495e').pack(side=tk.LEFT, padx=10)
        tk.Checkbutton(chk_frame, text="Строчные буквы (a-z)", variable=self.use_lowercase,
                      bg='#34495e', fg='white', selectcolor='#34495e').pack(side=tk.LEFT, padx=10)
        tk.Checkbutton(chk_frame, text="Цифры (0-9)", variable=self.use_digits,
                      bg='#34495e', fg='white', selectcolor='#34495e').pack(side=tk.LEFT, padx=10)
        tk.Checkbutton(chk_frame, text="Спецсимволы (!@#$%^&*)", variable=self.use_symbols,
                      bg='#34495e', fg='white', selectcolor='#34495e').pack(side=tk.LEFT, padx=10)
        
        # Кнопка генерации
        self.generate_btn = tk.Button(settings_frame, text="🎲 Сгенерировать пароль", 
                                      font=('Arial', 14, 'bold'), bg='#27ae60', fg='white',
                                      command=self.generate_password, cursor='hand2',
                                      padx=20, pady=10)
        self.generate_btn.grid(row=2, column=0, columnspan=3, pady=20)
        
        # Фрейм для отображения пароля
        password_frame = tk.Frame(main_frame, bg='#34495e', relief=tk.RAISED, bd=2)
        password_frame.pack(pady=10, padx=20, fill=tk.X)
        
        tk.Label(password_frame, text="Сгенерированный пароль:", font=('Arial', 12),
                bg='#34495e', fg='white').pack(pady=10)
        
        self.password_var = tk.StringVar()
        self.password_entry = tk.Entry(password_frame, textvariable=self.password_var,
                                       font=('Courier', 14), justify='center',
                                       state='readonly', readonlybackground='white')
        self.password_entry.pack(pady=10, padx=20, fill=tk.X)
        
        # Кнопка копирования
        self.copy_btn = tk.Button(password_frame, text="📋 Копировать в буфер", 
                                  font=('Arial', 10), bg='#3498db', fg='white',
                                  command=self.copy_to_clipboard, cursor='hand2')
        self.copy_btn.pack(pady=10)
        
        # История паролей
        history_frame = tk.Frame(main_frame, bg='#34495e', relief=tk.RAISED, bd=2)
        history_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        tk.Label(history_frame, text="📜 История паролей", font=('Arial', 14, 'bold'),
                bg='#34495e', fg='white').pack(pady=10)
        
        # Таблица истории
        columns = ("Время", "Длина", "Пароль")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=8)
        
        self.history_tree.heading("Время", text="Дата и время")
        self.history_tree.heading("Длина", text="Длина")
        self.history_tree.heading("Пароль", text="Пароль")
        
        self.history_tree.column("Время", width=150)
        self.history_tree.column("Длина", width=80)
        self.history_tree.column("Пароль", width=300)
        
        scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scrollbar.set)
        
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
        
        # Кнопки управления историей
        btn_frame = tk.Frame(history_frame, bg='#34495e')
        btn_frame.pack(pady=10)
        
        tk.Button(btn_frame, text="🗑️ Очистить историю", bg='#e74c3c', fg='white',
                 command=self.clear_history, cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="💾 Сохранить историю", bg='#27ae60', fg='white',
                 command=self.save_history, cursor='hand2').pack(side=tk.LEFT, padx=5)
    
    def generate_password(self):
        # Проверка, что выбран хотя бы один тип символов
        if not (self.use_uppercase.get() or self.use_lowercase.get() or 
                self.use_digits.get() or self.use_symbols.get()):
            messagebox.showwarning("Ошибка", "Выберите хотя бы один тип символов!")
            return
        
        # Проверка длины
        length = self.length_var.get()
        if length < 6:
            messagebox.showwarning("Ошибка", "Минимальная длина пароля - 6 символов!")
            return
        if length > 32:
            messagebox.showwarning("Ошибка", "Максимальная длина пароля - 32 символа!")
            return
        
        # Создание набора символов
        characters = ""
        if self.use_uppercase.get():
            characters += string.ascii_uppercase
        if self.use_lowercase.get():
            characters += string.ascii_lowercase
        if self.use_digits.get():
            characters += string.digits
        if self.use_symbols.get():
            characters += "!@#$%^&*()_+-=[]{}|;:,.<>?"
        
        # Генерация пароля
        password = ''.join(random.choice(characters) for _ in range(length))
        
        # Отображение пароля
        self.password_var.set(password)
        
        # Сохранение в историю
        self.add_to_history(password, length)
    
    def add_to_history(self, password, length):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.history.append({
            "time": timestamp,
            "length": length,
            "password": password
        })
        
        # Ограничиваем историю 50 записями
        if len(self.history) > 50:
            self.history = self.history[-50:]
        
        self.save_history()
        self.display_history()
    
    def display_history(self):
        # Очищаем таблицу
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        # Отображаем историю
        for entry in reversed(self.history):  # Показываем новые сверху
            self.history_tree.insert("", 0, values=(entry["time"], entry["length"], entry["password"]))
    
    def copy_to_clipboard(self):
        password = self.password_var.get()
        if password:
            self.root.clipboard_clear()
            self.root.clipboard_append(password)
            messagebox.showinfo("Успех", "Пароль скопирован в буфер обмена!")
    
    def clear_history(self):
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
            self.history = []
            self.save_history()
            self.display_history()
            messagebox.showinfo("Успех", "История очищена!")
    
    def save_history(self):
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.history, f, indent=2, ensure_ascii=False)
    
    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []

if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordGenerator(root)
    root.mainloop()