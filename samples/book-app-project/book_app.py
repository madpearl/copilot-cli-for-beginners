import sys
from books import BookCollection
from utils import show_books


# Global collection instance
collection = BookCollection()


def handle_list() -> None:
    books = collection.list_books()
    show_books(books)


def handle_add() -> None:
    print("\nAdd a New Book\n")

    title = input("Title: ").strip()
    author = input("Author: ").strip()
    year_str = input("Year: ").strip()

    try:
        if not year_str:
            print("\nError: Year is required.\n")
            return
        year = int(year_str)
        collection.add_book(title, author, year)
        print("\nBook added successfully.\n")
    except ValueError as e:
        print(f"\nError: {e}\n")


def handle_remove() -> None:
    print("\nRemove a Book\n")

    title = input("Enter the title of the book to remove: ").strip()

    if collection.remove_book(title):
        print(f"\n'{title}' removed successfully.\n")
    else:
        print(f"\nNo book found with title '{title}'.\n")


def handle_find() -> None:
    print("\nFind Books by Author\n")

    author = input("Author name: ").strip()
    books = collection.find_by_author(author)

    show_books(books)


def handle_search_years() -> None:
    print("\nSearch Books by Year Range\n")

    try:
        start_str = input("Start year: ").strip()
        end_str = input("End year: ").strip()

        if not start_str or not end_str:
            print("\nError: Both start and end year are required.\n")
            return

        start_year = int(start_str)
        end_year = int(end_str)
        books = collection.find_by_year_range(start_year, end_year)
        show_books(books)
    except ValueError as e:
        print(f"\nError: {e}\n")


def show_help() -> None:
    print("""
Book Collection Helper

Commands:
  list     - Show all books
  add      - Add a new book
  remove   - Remove a book by title
  find     - Find books by author
  search   - Search books by year range
  help     - Show this help message
""")


def main() -> None:
    if len(sys.argv) < 2:
        show_help()
        return

    commands = {
        "list": handle_list,
        "add": handle_add,
        "remove": handle_remove,
        "find": handle_find,
        "search": handle_search_years,
        "help": show_help,
    }

    command = sys.argv[1].lower()
    action = commands.get(command)

    if action:
        action()
    else:
        print(f"Unknown command: '{command}'\n")
        show_help()


if __name__ == "__main__":
    main()
