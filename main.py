#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Book Tracker - Простой запуск
Упрощённая версия для быстрого запуска
"""

import os
import sys

def main():
    # Проверяем существование файла приложения
    if not os.path.exists("book_tracker.py"):
        print("Ошибка: Файл book_tracker.py не найден!")
        print("Убедитесь, что файл book_tracker.py находится в текущей папке.")
        input("\nНажмите Enter для выхода...")
        sys.exit(1)
    
    try:
        # Импортируем и запускаем приложение
        from book_tracker import BookTracker
        from tkinter import Tk
        
        root = Tk()
        app = BookTracker(root)
        root.mainloop()
        
    except ImportError as e:
        print(f"Ошибка импорта: {e}")
        print("Убедитесь, что у вас установлен Python и все необходимые модули.")
        input("\nНажмите Enter для выхода...")
        sys.exit(1)
    except Exception as e:
        print(f"Ошибка при запуске: {e}")
        input("\nНажмите Enter для выхода...")
        sys.exit(1)

if __name__ == "__main__":
    main()