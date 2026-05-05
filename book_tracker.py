import json
import os
from tkinter import *
from tkinter import ttk, messagebox
from tkinter import filedialog

class BookTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Book Tracker - Трекер прочитанных книг")
        self.root.geometry("950x650")
        self.root.resizable(True, True)
        
        self.data_file = "books.json"
        self.books = []
        self.filtered_books = []
        
        self.load_data()
        self.create_input_frame()
        self.create_filter_frame()
        self.create_tree_view()
        self.create_button_frame()
        self.refresh_display()
    
    def create_input_frame(self):
        input_frame = LabelFrame(self.root, text="Добавление новой книги", padx=10, pady=10, font=("Arial", 10, "bold"))
        input_frame.pack(fill="x", padx=10, pady=5)
        
        labels = ["Название книги:", "Автор:", "Жанр:", "Количество страниц:"]
        self.entries = {}
        
        for i, label in enumerate(labels):
            Label(input_frame, text=label, font=("Arial", 10)).grid(row=i, column=0, sticky="w", padx=5, pady=8)
            entry = Entry(input_frame, width=35, font=("Arial", 10))
            entry.grid(row=i, column=1, padx=5, pady=8)
            self.entries[label] = entry
        
        add_btn = Button(input_frame, text="Добавить книгу", command=self.add_book,
                        bg="#4CAF50", fg="white", font=("Arial", 11, "bold"), padx=20, pady=5)
        add_btn.grid(row=4, column=0, columnspan=2, pady=15)
    
    def create_filter_frame(self):
        filter_frame = LabelFrame(self.root, text="Фильтрация", padx=10, pady=10, font=("Arial", 10, "bold"))
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        Label(filter_frame, text="Фильтр по жанру:", font=("Arial", 10)).grid(row=0, column=0, padx=5, pady=5)
        self.genre_filter = StringVar()
        self.genre_filter.set("Все")
        genre_combo = ttk.Combobox(filter_frame, textvariable=self.genre_filter, width=25, font=("Arial", 10))
        genre_combo.grid(row=0, column=1, padx=5, pady=5)
        
        Label(filter_frame, text="Фильтр по страницам:", font=("Arial", 10)).grid(row=0, column=2, padx=5, pady=5)
        self.page_filter = StringVar()
        self.page_filter.set("Все")
        page_combo = ttk.Combobox(filter_frame, textvariable=self.page_filter, 
                                  values=["Все", "Больше 200", "Меньше 200", "Равно 200"], 
                                  width=18, font=("Arial", 10))
        page_combo.grid(row=0, column=3, padx=5, pady=5)
        
        apply_btn = Button(filter_frame, text="Применить фильтр", command=self.apply_filter,
                          bg="#2196F3", fg="white", font=("Arial", 10), padx=15)
        apply_btn.grid(row=0, column=4, padx=10, pady=5)
        
        reset_btn = Button(filter_frame, text="Сбросить фильтр", command=self.reset_filter,
                          bg="#FF9800", fg="white", font=("Arial", 10), padx=15)
        reset_btn.grid(row=0, column=5, padx=5, pady=5)
        
        self.update_genre_list()
    
    def create_tree_view(self):
        tree_frame = Frame(self.root)
        tree_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        scroll_y = Scrollbar(tree_frame, orient="vertical")
        scroll_x = Scrollbar(tree_frame, orient="horizontal")
        
        columns = ("ID", "Название", "Автор", "Жанр", "Страницы")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings",
                                 yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        self.tree.heading("ID", text="ID")
        self.tree.heading("Название", text="Название")
        self.tree.heading("Автор", text="Автор")
        self.tree.heading("Жанр", text="Жанр")
        self.tree.heading("Страницы", text="Страницы")
        
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Название", width=300)
        self.tree.column("Автор", width=200)
        self.tree.column("Жанр", width=150)
        self.tree.column("Страницы", width=100, anchor="center")
        
        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scroll_y.pack(side="right", fill="y")
        scroll_x.pack(side="bottom", fill="x")
        
        self.tree.bind("<Double-Button-1>", self.delete_book)
        
        style = ttk.Style()
        style.configure("Treeview", font=("Arial", 9))
        style.configure("Treeview.Heading", font=("Arial", 10, "bold"))
    
    def create_button_frame(self):
        button_frame = Frame(self.root)
        button_frame.pack(fill="x", padx=10, pady=10)
        
        self.stats_label = Label(button_frame, text="", font=("Arial", 10), fg="#333")
        self.stats_label.pack(side="left", padx=10)
        
        save_btn = Button(button_frame, text="Сохранить в JSON", command=self.save_to_json,
                         bg="#9C27B0", fg="white", font=("Arial", 10), padx=15)
        save_btn.pack(side="right", padx=5)
        
        load_btn = Button(button_frame, text="Загрузить из JSON", command=self.load_from_json,
                         bg="#00BCD4", fg="white", font=("Arial", 10), padx=15)
        load_btn.pack(side="right", padx=5)
        
        delete_all_btn = Button(button_frame, text="Удалить всё", command=self.delete_all_books,
                               bg="#F44336", fg="white", font=("Arial", 10), padx=15)
        delete_all_btn.pack(side="right", padx=5)
    
    def validate_input(self, title, author, genre, pages_str):
        if not all([title, author, genre, pages_str]):
            messagebox.showwarning("Ошибка ввода", "Пожалуйста, заполните все поля!")
            return False
        
        try:
            pages = int(pages_str)
            if pages <= 0:
                messagebox.showwarning("Ошибка ввода", "Количество страниц должно быть положительным числом!")
                return False
        except ValueError:
            messagebox.showwarning("Ошибка ввода", "Количество страниц должно быть целым числом!")
            return False
        
        return True
    
    def add_book(self):
        title = self.entries["Название книги:"].get().strip()
        author = self.entries["Автор:"].get().strip()
        genre = self.entries["Жанр:"].get().strip()
        pages_str = self.entries["Количество страниц:"].get().strip()
        
        if not self.validate_input(title, author, genre, pages_str):
            return
        
        pages = int(pages_str)
        book_id = len(self.books) + 1
        book = {
            "id": book_id,
            "title": title,
            "author": author,
            "genre": genre,
            "pages": pages
        }
        
        self.books.append(book)
        
        for entry in self.entries.values():
            entry.delete(0, END)
        
        self.update_genre_list()
        self.apply_filter()
        self.save_data()
        
        messagebox.showinfo("Успех", f"Книга \"{title}\" успешно добавлена!")
    
    def delete_book(self, event):
        selected_item = self.tree.selection()
        if selected_item:
            item = self.tree.item(selected_item[0])
            book_id = int(item['values'][0])
            
            result = messagebox.askyesno("Подтверждение", 
                                        f"Удалить книгу \"{item['values'][1]}\"?")
            if result:
                self.books = [book for book in self.books if book["id"] != book_id]
                
                for i, book in enumerate(self.books, 1):
                    book["id"] = i
                
                self.update_genre_list()
                self.apply_filter()
                self.save_data()
                
                messagebox.showinfo("Успех", "Книга удалена!")
    
    def delete_all_books(self):
        if self.books:
            result = messagebox.askyesno("Подтверждение", 
                                        "Вы уверены, что хотите удалить ВСЕ книги?")
            if result:
                self.books = []
                self.filtered_books = []
                self.update_genre_list()
                self.refresh_display()
                self.save_data()
                messagebox.showinfo("Успех", "Все книги удалены!")
    
    def apply_filter(self):
        genre = self.genre_filter.get()
        page_condition = self.page_filter.get()
        
        self.filtered_books = self.books.copy()
        
        if genre != "Все":
            self.filtered_books = [book for book in self.filtered_books 
                                  if book["genre"] == genre]
        
        if page_condition == "Больше 200":
            self.filtered_books = [book for book in self.filtered_books 
                                  if book["pages"] > 200]
        elif page_condition == "Меньше 200":
            self.filtered_books = [book for book in self.filtered_books 
                                  if book["pages"] < 200]
        elif page_condition == "Равно 200":
            self.filtered_books = [book for book in self.filtered_books 
                                  if book["pages"] == 200]
        
        self.refresh_display()
    
    def reset_filter(self):
        self.genre_filter.set("Все")
        self.page_filter.set("Все")
        self.apply_filter()
    
    def refresh_display(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        books_to_show = self.filtered_books if self.filtered_books else self.books
        for book in books_to_show:
            self.tree.insert("", "end", values=(
                book["id"],
                book["title"],
                book["author"],
                book["genre"],
                book["pages"]
            ))
        
        total_books = len(self.books)
        total_pages = sum(book["pages"] for book in self.books)
        avg_pages = total_pages // total_books if total_books > 0 else 0
        
        self.stats_label.config(
            text=f"📚 Всего книг: {total_books} | 📖 Всего страниц: {total_pages} | "
                 f"📊 Среднее: {avg_pages} стр."
        )
    
    def update_genre_list(self):
        genres = sorted(set(book["genre"] for book in self.books))
        if hasattr(self, 'genre_filter'):
            for widget in self.genre_filter.master.winfo_children():
                if isinstance(widget, ttk.Combobox) and widget.get() == self.genre_filter.get():
                    widget.config(values=["Все"] + genres)
                    break
    
    def save_data(self):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.books, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
    
    def load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.books = json.load(f)
            except Exception as e:
                print(f"Ошибка загрузки: {e}")
                self.books = []
        else:
            self.books = []
    
    def save_to_json(self):
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Сохранить как"
        )
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.books, f, ensure_ascii=False, indent=2)
                messagebox.showinfo("Успех", f"Данные сохранены в {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось сохранить файл: {e}")
    
    def load_from_json(self):
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            title="Выберите JSON файл"
        )
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    self.books = json.load(f)
                
                for i, book in enumerate(self.books, 1):
                    book["id"] = i
                
                self.update_genre_list()
                self.apply_filter()
                self.save_data()
                messagebox.showinfo("Успех", f"Данные загружены из {filename}")
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось загрузить файл: {e}")


if __name__ == "__main__":
    root = Tk()
    app = BookTracker(root)
    root.mainloop()