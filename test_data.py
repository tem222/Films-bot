import json
import tempfile
import unittest
from pathlib import Path

from data import delete_film, edit_film, filter_films, get_films, search_films_by_actor


TEST_FIXTURE = {
    "films": [
        {
            "name": "Harry Potter and the Philosopher's Stone",
            "description": "Fantasy film from 2001 with Daniel Radcliffe, Rupert Grint and Emma Watson.",
            "rating": 7.1,
            "genre": "Fantasy",
            "year": 2001,
            "actors": ["Daniel Radcliffe", "Rupert Grint", "Emma Watson"],
            "poster": "poster1.jpg",
        },
        {
            "name": "Garfield: The Movie",
            "description": "Comedy film from 2004 featuring Bill Murray as Garfield.",
            "rating": 3.52,
            "genre": "Comedy",
            "year": 2004,
            "actors": ["Breckin Meyer", "Jennifer Love Hewitt", "Bill Murray"],
            "poster": "poster2.jpg",
        },
    ]
}


class FilmDataTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.file_path = Path(self.temp_dir.name) / "data.json"
        self.file_path.write_text(
            json.dumps(TEST_FIXTURE, ensure_ascii=False, indent=4),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_search_by_actor_returns_matching_movie(self) -> None:
        """Вхід: actor='Emma Watson'. Очікування: знайдено лише Harry Potter."""
        result = search_films_by_actor("Emma Watson", file_path=self.file_path)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "Harry Potter and the Philosopher's Stone")

    def test_filter_by_genre_and_year_returns_single_match(self) -> None:
        """Вхід: genre='Fantasy', year=2001. Очікування: один збіг Harry Potter."""
        result = filter_films(self.file_path, genre="Fantasy", year=2001)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["year"], 2001)
        self.assertEqual(result[0]["genre"], "Fantasy")

    def test_delete_film_rejects_empty_identifier(self) -> None:
        """Вхід: film_id=''. Очікування: ValueError з чітким повідомленням."""
        with self.assertRaisesRegex(ValueError, "Потрібно вказати номер фільму"):
            delete_film("", file_path=self.file_path)

    def test_delete_film_removes_item_from_storage(self) -> None:
        """Вхід: film_id=1. Очікування: другий фільм видаляється зі сховища."""
        deleted = delete_film(1, file_path=self.file_path)
        films = get_films(file_path=self.file_path)
        self.assertEqual(deleted["name"], "Garfield: The Movie")
        self.assertEqual(len(films), 1)

    def test_edit_film_updates_multiple_fields(self) -> None:
        """Вхід: film_id=0, updates genre/year/actors. Очікування: поля змінені та збережені."""
        updated = edit_film(
            0,
            {
                "genre": "Adventure",
                "year": 2002,
                "actors": "Daniel Radcliffe, Emma Watson",
            },
            file_path=self.file_path,
        )
        self.assertEqual(updated["genre"], "Adventure")
        self.assertEqual(updated["year"], 2002)
        self.assertEqual(updated["actors"], ["Daniel Radcliffe", "Emma Watson"])

    def test_edit_film_rejects_empty_value(self) -> None:
        """Вхід: updates={'genre': '   '}. Очікування: ValueError про порожнє поле."""
        with self.assertRaisesRegex(ValueError, "Поле genre не може бути порожнім"):
            edit_film(0, {"genre": "   "}, file_path=self.file_path)


if __name__ == "__main__":
    unittest.main()
