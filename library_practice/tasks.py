import os
import json
import sqlite3
from pathlib import Path

import django
from django.db.models.functions import Coalesce

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from library.models import AvailableTable, Book, BookCopy, BookSelection


def main():
    print("Книг в общем каталоге:", Book.objects.count())

    # Изучение базы данных
    print("\nДоступные таблицы:")

    for table in AvailableTable.objects.all():
        print(table.table_schema, table.table_name)

    print("\nПоля таблицы books:")

    for field in Book._meta.fields:
        print(field.column, field.get_internal_type())

    print("\nПоля таблицы copies:")

    for field in BookCopy._meta.fields:
        print(field.column, field.get_internal_type())

    print("\nПервые пять книг:")

    for book in Book.objects.order_by("id")[:5]:
        print(
            book.id,
            book.title,
            book.author,
            book.genre,
            book.publication_year
        )

    print("\nПервые пять строк таблицы экземпляров:")

    for copy in BookCopy.objects.order_by("book_id")[:5]:
        print(
            copy.book_id,
            copy.total_copies,
            copy.available_copies
        )

    print("\nСвязь таблиц:")

    copy = BookCopy.objects.select_related("book").first()

    if copy is not None:
        print("ID книги:", copy.book_id)
        print("Название:", copy.book.title)
        print("Всего экземпляров:", copy.total_copies)
        print("Доступно экземпляров:", copy.available_copies)

    # Задание 1. Книги Карамзина
    result1 = list(
        Book.objects.filter(author="Карамзин")
        .order_by("id")
        .values("id", "title")
    )

    print("\nЗадание 1. Книги Карамзина:")

    for book in result1:
        print(book)

    # Задание 2. Пять книг от Я до А
    result2 = list(
        Book.objects.order_by("-title", "id")
        .values("id", "title")[:5]
    )

    print("\nЗадание 2. Пять книг от Я до А:")

    for book in result2:
        print(book)

    # Задание 3. Наличие поэм
    result3 = list(
        Book.objects.filter(genre="поэма")
        .annotate(
            available_copies=Coalesce(
                "bookcopy__available_copies", 0
            )
        )
        .order_by("id")
        .values("id", "title", "available_copies")
    )

    print("\nЗадание 3. Наличие поэм:")

    for book in result3:
        print(book)

    # Задание 4. Книги вне наличия
    result4 = BookCopy.objects.filter(
        available_copies=0
    ).count()

    print("\nЗадание 4. Книги вне наличия:")
    print(result4)

    # Задание 5. Прочитанные книги
    selected_ids = [1, 4, 26]

    for book_id in selected_ids:
        BookSelection.objects.get_or_create(book_id=book_id)

    result5 = list(
        BookSelection.objects.order_by("book_id")
        .values_list("book_id", flat=True)
    )

    print("\nЗадание 5. Прочитанные книги:")
    print(result5)

    # Сохранение результатов в SQLite
    results = [
        (1, result1),
        (2, result2),
        (3, result3),
        (4, result4),
        (5, result5),
    ]

    db_path = Path(__file__).resolve().parent / "results.sqlite3"

    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                task_no INTEGER PRIMARY KEY,
                result_json TEXT NOT NULL
            )
        """)

    for task_no, result in results:
        cursor.execute("""
                INSERT INTO results (task_no, result_json)
                VALUES (?, ?)
                ON CONFLICT(task_no) DO UPDATE SET
                    result_json = excluded.result_json
            """, (task_no, json.dumps(result, ensure_ascii=False)))

    connection.commit()
    connection.close()

    # Повторное открытие локальной базы
    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    cursor.execute("""
            SELECT task_no, result_json
            FROM results
            ORDER BY task_no
        """)

    print("\nРезультаты из локальной базы SQLite:")

    for task_no, result_json in cursor.fetchall():
        print(f"Задание {task_no}:")
        print(json.loads(result_json))

    connection.close()


if __name__ == "__main__":
    main()