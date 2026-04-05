from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters.callback_data import CallbackData

class FilmCallback(CallbackData, prefix="film", sep=";"):
    id: int
    name: str

def films_keyboard_markup(films_list: list[dict], offset: int | None = None, skip: int | None = None):
    builder = InlineKeyboardBuilder()

    for index, film_data in enumerate(films_list):
        callback_data = FilmCallback(id=index, name=film_data["name"])
        builder.button(
            text=film_data["name"],
            callback_data=callback_data.pack()
        )

    builder.adjust(1)
    return builder.as_markup()