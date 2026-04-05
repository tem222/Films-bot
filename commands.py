# commands.py - модуль в якому оголошені всі необхідні команди(та їх фільтри)
from aiogram.filters import Command
from aiogram.types.bot_command import BotCommand

FILMS_COMMAND = Command('films')
START_COMMAND = Command('start')
FILM_CREATE_COMMAND = Command("create_film")

BOT_COMMANDS = [
    BotCommand(command='films', description="Перегляд списку фільмів"),
    BotCommand(command='start', description="Почати розмову"),
    BotCommand(command="create_film", description="Додати новий фільм"),
    BotCommand(command="search_movie", description="Пошук фільму за назвою"),
    BotCommand(command="filter_movies", description="Фільтрація фільмів за жанром"),
    BotCommand(command="delete_movie", description="Видалити фільм"),
    BotCommand(command="edit_movie", description="Редагувати опис фільму"),
]
