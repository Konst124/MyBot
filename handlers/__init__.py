# Пакет handlers — обработчики сообщений (роутеры бота).

from handlers.common import router as common_router
from handlers.tasks import router as tasks_router

# Порядок важен: сначала проверяются простые команды (/start, /help).
routers = [common_router, tasks_router]
