import json
import pytest
from books import Book, BookCollection


@pytest.fixture
def tmp_data_file(tmp_path, monkeypatch):
    """Use a temporary data file to avoid touching real data."""
    data_file = tmp_path / "data.json"
    monkeypatch.setattr("books.DATA_FILE", str(data_file))
    return data_file


@pytest.fixture
def empty_collection(tmp_data_file):
    """A BookCollection with no books."""
    return BookCollection()


@pytest.fixture
def sample_collection(tmp_data_file):
    """A BookCollection pre-loaded with sample books."""
    books = [
        {"title": "Dune", "author": "Frank Herbert", "year": 1965, "read": False},
        {"title": "1984", "author": "George Orwell", "year": 1949, "read": True},
        {"title": "The Hobbit", "author": "J.R.R. Tolkien", "year": 1937, "read": False},
    ]
    tmp_data_file.write_text(json.dumps(books))
    return BookCollection()


class TestAddBook:
    """Tests for BookCollection.add_book."""

    def test_add_book_happy_path(self, empty_collection):
        book = empty_collection.add_book("Dune", "Frank Herbert", 1965)

        assert book.title == "Dune"
        assert book.author == "Frank Herbert"
        assert book.year == 1965
        assert book.read is False

    def test_add_book_appears_in_list(self, empty_collection):
        empty_collection.add_book("Dune", "Frank Herbert", 1965)

        assert len(empty_collection.list_books()) == 1

    def test_add_multiple_books(self, empty_collection):
        empty_collection.add_book("Dune", "Frank Herbert", 1965)
        empty_collection.add_book("1984", "George Orwell", 1949)

        assert len(empty_collection.list_books()) == 2

    def test_add_book_persists_to_file(self, empty_collection, tmp_data_file):
        empty_collection.add_book("Dune", "Frank Herbert", 1965)

        data = json.loads(tmp_data_file.read_text())
        assert len(data) == 1
        assert data[0]["title"] == "Dune"

    def test_add_duplicate_title(self, empty_collection):
        empty_collection.add_book("Dune", "Frank Herbert", 1965)
        empty_collection.add_book("Dune", "Frank Herbert", 1965)

        assert len(empty_collection.list_books()) == 2

    def test_add_book_year_zero_is_valid(self, empty_collection):
        book = empty_collection.add_book("Title", "Author", 0)
        assert book.year == 0

    def test_add_book_empty_title_raises(self, empty_collection):
        with pytest.raises(ValueError, match="Title cannot be empty"):
            empty_collection.add_book("", "Author", 2000)

    def test_add_book_empty_author_raises(self, empty_collection):
        with pytest.raises(ValueError, match="Author cannot be empty"):
            empty_collection.add_book("Title", "", 2000)

    def test_add_book_negative_year_raises(self, empty_collection):
        with pytest.raises(ValueError, match="Year must be between"):
            empty_collection.add_book("Bad Book", "Author", -1)

    def test_add_book_future_year_raises(self, empty_collection):
        from datetime import date
        future_year = date.today().year + 1
        with pytest.raises(ValueError, match="Year must be between"):
            empty_collection.add_book("Future Book", "Author", future_year)

    def test_add_book_current_year_valid(self, empty_collection):
        from datetime import date
        current_year = date.today().year
        book = empty_collection.add_book("New Book", "Author", current_year)
        assert book.year == current_year

    def test_add_book_year_zero_valid(self, empty_collection):
        book = empty_collection.add_book("Ancient Text", "Unknown", 0)
        assert book.year == 0


class TestRemoveBook:
    """Tests for BookCollection.remove_book."""

    def test_remove_existing_book(self, sample_collection):
        result = sample_collection.remove_book("Dune")

        assert result is True
        assert len(sample_collection.list_books()) == 2

    def test_remove_nonexistent_book(self, sample_collection):
        result = sample_collection.remove_book("Nonexistent Book")

        assert result is False
        assert len(sample_collection.list_books()) == 3

    def test_remove_is_case_insensitive(self, sample_collection):
        result = sample_collection.remove_book("dune")

        assert result is True
        assert sample_collection.find_book_by_title("Dune") is None

    def test_remove_persists_to_file(self, sample_collection, tmp_data_file):
        sample_collection.remove_book("Dune")

        data = json.loads(tmp_data_file.read_text())
        assert len(data) == 2
        assert all(b["title"] != "Dune" for b in data)

    def test_remove_from_empty_collection(self, empty_collection):
        result = empty_collection.remove_book("Anything")

        assert result is False


class TestFindBookByTitle:
    """Tests for BookCollection.find_book_by_title."""

    def test_find_existing_book(self, sample_collection):
        book = sample_collection.find_book_by_title("Dune")

        assert book is not None
        assert book.title == "Dune"
        assert book.author == "Frank Herbert"

    def test_find_is_case_insensitive(self, sample_collection):
        book = sample_collection.find_book_by_title("the hobbit")

        assert book is not None
        assert book.title == "The Hobbit"

    def test_find_nonexistent_book(self, sample_collection):
        book = sample_collection.find_book_by_title("Nonexistent")

        assert book is None

    def test_find_in_empty_collection(self, empty_collection):
        book = empty_collection.find_book_by_title("Anything")

        assert book is None

    @pytest.mark.parametrize("search_title", [
        "DUNE",
        "dune",
        "Dune",
        "DuNe",
    ])
    def test_find_various_casings(self, sample_collection, search_title):
        book = sample_collection.find_book_by_title(search_title)
        assert book is not None


class TestFindByAuthor:
    """Tests for BookCollection.find_by_author."""

    def test_find_by_existing_author(self, sample_collection):
        books = sample_collection.find_by_author("Frank Herbert")

        assert len(books) == 1
        assert books[0].title == "Dune"

    def test_find_by_author_case_insensitive(self, sample_collection):
        books = sample_collection.find_by_author("frank herbert")

        assert len(books) == 1

    def test_find_by_nonexistent_author(self, sample_collection):
        books = sample_collection.find_by_author("Unknown Author")

        assert books == []

    def test_find_by_author_empty_collection(self, empty_collection):
        books = empty_collection.find_by_author("Anyone")

        assert books == []

    def test_find_multiple_books_by_same_author(self, empty_collection):
        empty_collection.add_book("Dune", "Frank Herbert", 1965)
        empty_collection.add_book("Dune Messiah", "Frank Herbert", 1969)

        books = empty_collection.find_by_author("Frank Herbert")
        assert len(books) == 2


class TestFindByYearRange:
    """Tests for BookCollection.find_by_year_range."""

    def test_find_books_in_range(self, sample_collection):
        books = sample_collection.find_by_year_range(1940, 1970)

        titles = [b.title for b in books]
        assert "1984" in titles      # 1949
        assert "Dune" in titles      # 1965
        assert "The Hobbit" not in titles  # 1937

    def test_single_year_range(self, sample_collection):
        books = sample_collection.find_by_year_range(1965, 1965)

        assert len(books) == 1
        assert books[0].title == "Dune"

    def test_range_includes_boundary_start(self, sample_collection):
        books = sample_collection.find_by_year_range(1937, 1937)

        assert len(books) == 1
        assert books[0].title == "The Hobbit"

    def test_range_includes_boundary_end(self, sample_collection):
        books = sample_collection.find_by_year_range(1949, 1949)

        assert len(books) == 1
        assert books[0].title == "1984"

    def test_wide_range_returns_all(self, sample_collection):
        books = sample_collection.find_by_year_range(0, 9999)

        assert len(books) == 3

    def test_no_matches_returns_empty(self, sample_collection):
        books = sample_collection.find_by_year_range(2200, 2300)

        assert books == []

    def test_start_greater_than_end_raises(self, empty_collection):
        with pytest.raises(ValueError, match="Start year must be less than or equal"):
            empty_collection.find_by_year_range(2000, 1900)

    def test_empty_collection(self, empty_collection):
        books = empty_collection.find_by_year_range(1900, 2000)

        assert books == []


class TestMarkAsRead:
    """Tests for BookCollection.mark_as_read."""

    def test_mark_existing_book_as_read(self, sample_collection):
        result = sample_collection.mark_as_read("Dune")

        assert result is True
        book = sample_collection.find_book_by_title("Dune")
        assert book.read is True

    def test_mark_nonexistent_book(self, sample_collection):
        result = sample_collection.mark_as_read("Nonexistent")

        assert result is False

    def test_mark_already_read_book(self, sample_collection):
        # "1984" is already read in sample data
        result = sample_collection.mark_as_read("1984")

        assert result is True
        book = sample_collection.find_book_by_title("1984")
        assert book.read is True

    def test_mark_is_case_insensitive(self, sample_collection):
        result = sample_collection.mark_as_read("the hobbit")

        assert result is True
        book = sample_collection.find_book_by_title("The Hobbit")
        assert book.read is True

    def test_mark_only_affects_target_book(self, sample_collection):
        sample_collection.mark_as_read("Dune")

        hobbit = sample_collection.find_book_by_title("The Hobbit")
        assert hobbit.read is False

    def test_mark_persists_to_file(self, sample_collection, tmp_data_file):
        sample_collection.mark_as_read("Dune")

        data = json.loads(tmp_data_file.read_text())
        dune = next(b for b in data if b["title"] == "Dune")
        assert dune["read"] is True


class TestEdgeCases:
    """Tests for edge cases and data loading."""

    def test_load_empty_file(self, tmp_data_file):
        tmp_data_file.write_text("[]")
        collection = BookCollection()

        assert collection.list_books() == []

    def test_load_missing_file(self, tmp_data_file):
        # File doesn't exist (fixture didn't create it)
        collection = BookCollection()

        assert collection.list_books() == []

    def test_load_corrupted_json(self, tmp_data_file):
        tmp_data_file.write_text("{invalid json content!!")
        collection = BookCollection()

        assert collection.list_books() == []

    def test_list_books_returns_all(self, sample_collection):
        books = sample_collection.list_books()

        assert len(books) == 3

    def test_book_dataclass_defaults(self):
        book = Book(title="Test", author="Author", year=2000)

        assert book.read is False

    def test_persistence_across_instances(self, tmp_data_file):
        collection1 = BookCollection()
        collection1.add_book("Dune", "Frank Herbert", 1965)

        collection2 = BookCollection()
        assert len(collection2.list_books()) == 1
        assert collection2.list_books()[0].title == "Dune"
