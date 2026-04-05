import asyncio
import logging
import sys
from pathlib import Path

from aiogram import Bot, Dispatcher, html
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, FSInputFile, Message, ReplyKeyboardRemove

from commands import BOT_COMMANDS, FILM_CREATE_COMMAND, FILMS_COMMAND
from config import BOT_TOKEN as TOKEN
from data import add_film, get_films, save_films
from external import async_log_function_call
from keyboards import FilmCallback, films_keyboard_markup
from models import Film


dp = Dispatcher()


class FilmForm(StatesGroup):
    name = State()
    description = State()
    rating = State()
    genre = State()
    actors = State()
    poster = State()


class MovieStates(StatesGroup):
    search_query = State()
    filter_criteria = State()
    delete_query = State()
    edit_query = State()
    edit_description = State()


def build_film_text(film: Film) -> str:
    return (
        f"Фільм: {html.quote(film.name)}\n"
        f"Опис: {html.quote(film.description)}\n"
        f"Рейтинг: {film.rating}\n"
        f"Жанр: {html.quote(film.genre)}\n"
        f"Актори: {html.quote(', '.join(film.actors))}\n"
    )


async def send_film_card(message: Message, film: Film) -> None:
    text = build_film_text(film)
    poster = film.poster.strip()

    if poster and Path(poster).exists():
        await message.answer_photo(
            photo=FSInputFile(poster),
            caption=text,
        )
        return

    if poster:
        try:
            await message.answer_photo(
                photo=poster,
                caption=text,
            )
            return
        except TelegramBadRequest:
            pass

    await message.answer(text)


@dp.message(CommandStart())
@async_log_function_call
async def command_start_handler(message: Message) -> None:
    user_name = html.quote(message.from_user.full_name)
    await message.answer(
        f"Вітаю, {user_name}!\n"
        f"Я перший бот Python розробника {html.bold(user_name)}."
    )


@dp.message(FILMS_COMMAND)
@async_log_function_call
async def films_handler(message: Message) -> None:
    data = get_films()
    markup = films_keyboard_markup(films_list=data)
    await message.answer(
        "Перелік фільмів. Натисніть на назву фільму, щоб отримати деталі.",
        reply_markup=markup,
    )


@dp.callback_query(FilmCallback.filter())
@async_log_function_call
async def callb_film(callback: CallbackQuery, callback_data: FilmCallback) -> None:
    film_id = callback_data.id
    film_data = get_films(film_id=film_id)
    film = Film(**film_data)

    await send_film_card(callback.message, film)
    await callback.answer()


@dp.message(FILM_CREATE_COMMAND)
@async_log_function_call
async def film_create(message: Message, state: FSMContext) -> None:
    await state.set_state(FilmForm.name)
    await message.answer(
        "Введіть назву фільму.",
        reply_markup=ReplyKeyboardRemove(),
    )


@dp.message(FilmForm.name)
@async_log_function_call
async def film_name(message: Message, state: FSMContext) -> None:
    await state.update_data(name=message.text)
    await state.set_state(FilmForm.description)
    await message.answer("Введіть опис фільму.")


@dp.message(FilmForm.description)
@async_log_function_call
async def film_description(message: Message, state: FSMContext) -> None:
    await state.update_data(description=message.text)
    await state.set_state(FilmForm.rating)
    await message.answer("Вкажіть рейтинг фільму від 0 до 10.")


@dp.message(FilmForm.rating)
@async_log_function_call
async def film_rating(message: Message, state: FSMContext) -> None:
    try:
        rating = float(message.text)
    except (TypeError, ValueError):
        await message.answer("Рейтинг має бути числом. Спробуйте ще раз.")
        return

    await state.update_data(rating=rating)
    await state.set_state(FilmForm.genre)
    await message.answer("Введіть жанр фільму.")


@dp.message(FilmForm.genre)
@async_log_function_call
async def film_genre(message: Message, state: FSMContext) -> None:
    await state.update_data(genre=message.text)
    await state.set_state(FilmForm.actors)
    await message.answer(
        text="Введіть акторів фільму через кому.\n"
        + html.bold("Наприклад: Emma Watson, Daniel Radcliffe"),
        reply_markup=ReplyKeyboardRemove(),
    )


@dp.message(FilmForm.actors)
@async_log_function_call
async def film_actors(message: Message, state: FSMContext) -> None:
    actors = [actor.strip() for actor in message.text.split(",") if actor.strip()]
    await state.update_data(actors=actors)
    await state.set_state(FilmForm.poster)
    await message.answer("Надішліть фото постера фільму.")


@dp.message(FilmForm.poster)
@async_log_function_call
async def film_poster(message: Message, state: FSMContext) -> None:
    if not message.photo:
        await message.answer("Будь ласка, надішліть саме фото постера.")
        return

    photo_id = message.photo[-1].file_id
    data = await state.update_data(poster=photo_id)
    film = Film(**data)

    add_film(film.model_dump())

    await state.clear()
    await message.answer(
        f"Фільм {html.quote(film.name)} успішно додано!",
        reply_markup=ReplyKeyboardRemove(),
    )


@dp.message(lambda message: message.text == "/search_movie")
@async_log_function_call
async def search_movie(message: Message, state: FSMContext) -> None:
    await message.answer("Введіть назву фільму для пошуку:")
    await state.set_state(MovieStates.search_query)


@dp.message(MovieStates.search_query)
@async_log_function_call
async def get_search_query(message: Message, state: FSMContext) -> None:
    query = message.text.lower()
    films = get_films()
    results = [film for film in films if query in film["name"].lower()]

    if results:
        for film in results:
            await message.answer(
                f"Знайдено: {html.quote(film['name'])} - {html.quote(film['description'])}"
            )
    else:
        await message.answer("Фільм не знайдено.")

    await state.clear()


@dp.message(lambda message: message.text == "/filter_movies")
@async_log_function_call
async def filter_movies(message: Message, state: FSMContext) -> None:
    await message.answer("Введіть жанр для фільтрації:")
    await state.set_state(MovieStates.filter_criteria)


@dp.message(MovieStates.filter_criteria)
@async_log_function_call
async def get_filter_criteria(message: Message, state: FSMContext) -> None:
    criteria = message.text.lower()
    films = get_films()
    filtered = [film for film in films if criteria in film["genre"].lower()]

    if filtered:
        for film in filtered:
            await message.answer(
                f"Знайдено: {html.quote(film['name'])} - {html.quote(film['description'])}"
            )
    else:
        await message.answer("Фільм не знайдено за цими критеріями.")

    await state.clear()


@dp.message(lambda message: message.text == "/delete_movie")
@async_log_function_call
async def delete_movie(message: Message, state: FSMContext) -> None:
    await message.answer("Введіть назву фільму, який бажаєте видалити:")
    await state.set_state(MovieStates.delete_query)


@dp.message(MovieStates.delete_query)
@async_log_function_call
async def get_delete_query(message: Message, state: FSMContext) -> None:
    film_to_delete = message.text.lower()
    films = get_films()

    for film in films:
        if film_to_delete == film["name"].lower():
            films.remove(film)
            save_films(films)
            await message.answer(f"Фільм '{html.quote(film['name'])}' видалено.")
            await state.clear()
            return

    await message.answer("Фільм не знайдено.")
    await state.clear()


@dp.message(lambda message: message.text == "/edit_movie")
@async_log_function_call
async def edit_movie(message: Message, state: FSMContext) -> None:
    await message.answer("Введіть назву фільму, який бажаєте редагувати:")
    await state.set_state(MovieStates.edit_query)


@dp.message(MovieStates.edit_query)
@async_log_function_call
async def get_edit_query(message: Message, state: FSMContext) -> None:
    film_to_edit = message.text.lower()
    films = get_films()

    for index, film in enumerate(films):
        if film_to_edit == film["name"].lower():
            await state.update_data(film_index=index)
            await message.answer("Введіть новий опис фільму:")
            await state.set_state(MovieStates.edit_description)
            return

    await message.answer("Фільм не знайдено.")
    await state.clear()


@dp.message(MovieStates.edit_description)
@async_log_function_call
async def update_description(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    film_index = data["film_index"]
    films = get_films()

    films[film_index]["description"] = message.text
    save_films(films)

    await message.answer(
        f"Фільм '{html.quote(films[film_index]['name'])}' оновлено."
    )
    await state.clear()


@async_log_function_call
async def main() -> None:
    async with Bot(
        token=TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    ) as bot:
        await bot.set_my_commands(BOT_COMMANDS)
        await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
