import logging
import inspect
from functools import wraps


def async_log_function_call(func):
    """Декоратор для логування викликів асинхронних функцій"""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        logger = logging.getLogger(__name__)
        msg = f"Відбувся виклик функції '{func.__name__}'"
        logger.info(msg=msg)

        # Залишаємо тільки ті kwargs, які є у функції
        signature = inspect.signature(func)
        allowed_kwargs = {
            key: value
            for key, value in kwargs.items()
            if key in signature.parameters
        }

        return await func(*args, **allowed_kwargs)

    return wrapper