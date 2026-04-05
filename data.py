import json


def get_films(file_path: str = "data.json", film_id: int | None = None) -> list[dict] | dict:
    with open(file_path, "r", encoding="utf-8") as fp:
        films = json.load(fp)   # тут одразу список

    if film_id is not None and 0 <= film_id < len(films):
        return films[film_id]

    return films


def save_films(
    films: list[dict],
    file_path: str = "data.json",
):
    with open(file_path, "w", encoding="utf-8") as fp:
        json.dump(
            films,
            fp,
            indent=4,
            ensure_ascii=False,
        )


def add_film(
    film: dict,
    file_path: str = "data.json",
):
    films = get_films(file_path=file_path, film_id=None)

    if films is None:
        films = []

    films.append(film)
    save_films(films, file_path=file_path)
