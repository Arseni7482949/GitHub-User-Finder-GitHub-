import tkinter as tk
from tkinter import ttk, messagebox
import requests
import json
import os
from datetime import datetime

class GitHubUserFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("GitHub User Finder")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # Файл для хранения избранных
        self.favorites_file = "favorites.json"
        self.favorites = self.load_favorites()
        
        # Создание GUI
        self.create_widgets()
        
        # Поиск при нажатии Enter
        self.search_entry.bind("<Return>", lambda event: self.search_users())
    
    def create_widgets(self):
        # Верхняя панель с поиском
        top_frame = ttk.Frame(self.root, padding="10")
        top_frame.pack(fill=tk.X)
        
        ttk.Label(top_frame, text="Поиск пользователя GitHub:", font=("Arial", 10)).pack(side=tk.LEFT, padx=(0, 10))
        
        self.search_entry = ttk.Entry(top_frame, font=("Arial", 10), width=40)
        self.search_entry.pack(side=tk.LEFT, padx=(0, 10))
        
        self.search_btn = ttk.Button(top_frame, text="🔍 Найти", command=self.search_users)
        self.search_btn.pack(side=tk.LEFT)
        
        # Панель с вкладками
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Вкладка "Результаты поиска"
        self.search_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.search_tab, text="Результаты поиска")
        
        # Вкладка "Избранное"
        self.favorites_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.favorites_tab, text="⭐ Избранное")
        
        # Создание таблиц результатов
        self.create_search_results()
        self.create_favorites_list()
    
    def create_search_results(self):
        # Фрейм для поиска
        frame = ttk.Frame(self.search_tab)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Таблица с результатами
        columns = ("avatar", "username", "name", "followers", "repos")
        self.search_tree = ttk.Treeview(frame, columns=columns, show="headings", 
                                        yscrollcommand=scrollbar.set, height=20)
        
        scrollbar.config(command=self.search_tree.yview)
        
        # Настройка колонок
        self.search_tree.heading("avatar", text="Аватар")
        self.search_tree.heading("username", text="Username")
        self.search_tree.heading("name", text="Имя")
        self.search_tree.heading("followers", text="Подписчики")
        self.search_tree.heading("repos", text="Репозитории")
        
        self.search_tree.column("avatar", width=80)
        self.search_tree.column("username", width=150)
        self.search_tree.column("name", width=200)
        self.search_tree.column("followers", width=100)
        self.search_tree.column("repos", width=100)
        
        self.search_tree.pack(fill=tk.BOTH, expand=True)
        
        # Кнопка добавления в избранное
        btn_frame = ttk.Frame(self.search_tab)
        btn_frame.pack(fill=tk.X, pady=10)
        
        self.add_fav_btn = ttk.Button(btn_frame, text="➕ Добавить выбранного в избранное", 
                                      command=self.add_to_favorites)
        self.add_fav_btn.pack()
        
        # Подсказка
        ttk.Label(self.search_tab, text="💡 Совет: Нажмите на пользователя в таблице, чтобы выбрать", 
                 foreground="gray").pack(pady=5)
    
    def create_favorites_list(self):
        # Фрейм для избранного
        frame = ttk.Frame(self.favorites_tab)
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Таблица избранного
        columns = ("username", "name", "followers", "repos", "added_date")
        self.fav_tree = ttk.Treeview(frame, columns=columns, show="headings",
                                     yscrollcommand=scrollbar.set, height=20)
        
        scrollbar.config(command=self.fav_tree.yview)
        
        # Настройка колонок
        self.fav_tree.heading("username", text="Username")
        self.fav_tree.heading("name", text="Имя")
        self.fav_tree.heading("followers", text="Подписчики")
        self.fav_tree.heading("repos", text="Репозитории")
        self.fav_tree.heading("added_date", text="Дата добавления")
        
        self.fav_tree.column("username", width=150)
        self.fav_tree.column("name", width=200)
        self.fav_tree.column("followers", width=100)
        self.fav_tree.column("repos", width=100)
        self.fav_tree.column("added_date", width=150)
        
        self.fav_tree.pack(fill=tk.BOTH, expand=True)
        
        # Кнопки управления избранным
        btn_frame = ttk.Frame(self.favorites_tab)
        btn_frame.pack(fill=tk.X, pady=10)
        
        self.remove_fav_btn = ttk.Button(btn_frame, text="❌ Удалить выбранного из избранного",
                                        command=self.remove_from_favorites)
        self.remove_fav_btn.pack(side=tk.LEFT, padx=5)
        
        self.refresh_fav_btn = ttk.Button(btn_frame, text="🔄 Обновить данные избранных",
                                         command=self.refresh_favorites)
        self.refresh_fav_btn.pack(side=tk.LEFT, padx=5)
        
        # Загрузка избранных
        self.load_favorites_to_tree()
    
    def search_users(self):
        """Поиск пользователей GitHub"""
        query = self.search_entry.get().strip()
        
        # Проверка на пустой ввод
        if not query:
            messagebox.showwarning("Предупреждение", "Поле поиска не может быть пустым!")
            return
        
        # Очистка предыдущих результатов
        for item in self.search_tree.get_children():
            self.search_tree.delete(item)
        
        try:
            # API запрос - поиск пользователей
            url = f"https://api.github.com/search/users?q={query}&per_page=30"
            response = requests.get(url)
            response.raise_for_status()
            
            data = response.json()
            users = data.get("items", [])
            
            if not users:
                messagebox.showinfo("Результаты поиска", f"Пользователи по запросу '{query}' не найдены.")
                return
            
            # Отображение результатов
            for user in users:
                # Получение дополнительной информации о пользователе
                user_url = user["url"]
                user_response = requests.get(user_url)
                user_data = user_response.json()
                
                avatar_url = user["avatar_url"]
                username = user["login"]
                name = user_data.get("name", "Не указано")
                followers = user_data.get("followers", 0)
                repos = user_data.get("public_repos", 0)
                
                # Добавление строки в таблицу
                self.search_tree.insert("", tk.END, values=(avatar_url, username, name, followers, repos),
                                       tags=(username,))
            
            messagebox.showinfo("Успех", f"Найдено {len(users)} пользователей")
            
        except requests.exceptions.RequestException as e:
            messagebox.showerror("Ошибка", f"Не удалось выполнить поиск:\n{str(e)}")
    
    def add_to_favorites(self):
        """Добавление выбранного пользователя в избранное"""
        selected = self.search_tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Пожалуйста, выберите пользователя для добавления в избранное!")
            return
        
        for item in selected:
            values = self.search_tree.item(item)["values"]
            username = values[1]
            
            # Проверка, не добавлен ли уже в избранное
            if username in self.favorites:
                messagebox.showinfo("Информация", f"Пользователь {username} уже в избранном!")
                continue
            
            # Добавление в избранное
            self.favorites[username] = {
                "username": username,
                "name": values[2],
                "followers": values[3],
                "repos": values[4],
                "avatar_url": values[0],
                "added_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            
            self.save_favorites()
            self.load_favorites_to_tree()
            messagebox.showinfo("Успех", f"Пользователь {username} добавлен в избранное!")
    
    def remove_from_favorites(self):
        """Удаление выбранного пользователя из избранного"""
        selected = self.fav_tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Пожалуйста, выберите пользователя для удаления из избранного!")
            return
        
        for item in selected:
            values = self.fav_tree.item(item)["values"]
            username = values[0]
            
            if username in self.favorites:
                del self.favorites[username]
        
        self.save_favorites()
        self.load_favorites_to_tree()
        messagebox.showinfo("Успех", "Пользователь(и) удалены из избранного!")
    
    def refresh_favorites(self):
        """Обновление данных избранных пользователей (актуальные данные из API)"""
        if not self.favorites:
            messagebox.showinfo("Информация", "Список избранных пуст!")
            return
        
        updated = 0
        for username in list(self.favorites.keys()):
            try:
                # Запрос актуальных данных
                url = f"https://api.github.com/users/{username}"
                response = requests.get(url)
                response.raise_for_status()
                
                user_data = response.json()
                self.favorites[username].update({
                    "name": user_data.get("name", "Не указано"),
                    "followers": user_data.get("followers", 0),
                    "repos": user_data.get("public_repos", 0),
                    "avatar_url": user_data.get("avatar_url", "")
                })
                updated += 1
            except:
                continue
        
        self.save_favorites()
        self.load_favorites_to_tree()
        messagebox.showinfo("Успех", f"Обновлены данные для {updated} пользователей!")
    
    def load_favorites_to_tree(self):
        """Загрузка избранных в таблицу"""
        # Очистка таблицы
        for item in self.fav_tree.get_children():
            self.fav_tree.delete(item)
        
        # Заполнение таблицы
        for username, data in self.favorites.items():
            self.fav_tree.insert("", tk.END, values=(
                data["username"],
                data["name"],
                data["followers"],
                data["repos"],
                data.get("added_date", "Не указано")
            ))
    
    def load_favorites(self):
        """Загрузка избранных из JSON файла"""
        if os.path.exists(self.favorites_file):
            try:
                with open(self.favorites_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_favorites(self):
        """Сохранение избранных в JSON файл"""
        with open(self.favorites_file, "w", encoding="utf-8") as f:
            json.dump(self.favorites, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    root = tk.Tk()
    app = GitHubUserFinder(root)
    root.mainloop()