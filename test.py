import pytest
import aiohttp
import os
from unittest.mock import patch, AsyncMock, MagicMock


class AsyncContextManager:
    """Класс для создания асинхронного контекстного менеджера"""
    def __init__(self, return_value):
        self.return_value = return_value
    
    async def __aenter__(self):
        return self.return_value
    
    async def __aexit__(self, *args):
        return False


# Мокируем переменные окружения перед импортом main
os.environ['BOT_TOKEN'] = '1234567890:ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghij'

# Мокируем Bot и Dispatcher перед импортом main
with patch('aiogram.Bot'), patch('aiogram.Dispatcher'):
    from main import get_random_quote, API_URL


@pytest.mark.asyncio
async def test_get_random_quote_success():
    """Тест успешного запроса к API"""
    # Мокируем успешный ответ от API
    mock_response_data = {
        'quoteText': 'Тестовая цитата',
        'quoteAuthor': 'Тестовый автор'
    }
    
    # Создаем мок для ответа
    mock_response = MagicMock()
    mock_response.status = 200
    mock_response.json = AsyncMock(return_value=mock_response_data)
    
    # Создаем мок для метода post, который возвращает асинхронный контекстный менеджер
    def mock_post(*args, **kwargs):
        return AsyncContextManager(mock_response)
    
    # Создаем мок для сессии
    mock_session = MagicMock()
    mock_session.post = mock_post
    
    # Мокируем ClientSession
    with patch('main.aiohttp.ClientSession', return_value=AsyncContextManager(mock_session)):
        result = await get_random_quote()
    
    # Проверяем, что результат содержит правильный формат
    assert '💬' in result
    assert 'Тестовая цитата' in result
    assert '— Тестовый автор' in result
    assert result == '💬 Тестовая цитата\n\n— Тестовый автор'


@pytest.mark.asyncio
async def test_get_random_quote_404_error():
    """Тест неуспешного запроса (статус код 404)"""
    # Создаем мок для ответа с ошибкой 404
    mock_response = MagicMock()
    mock_response.status = 404
    
    # Создаем мок для метода post, который возвращает асинхронный контекстный менеджер
    def mock_post(*args, **kwargs):
        return AsyncContextManager(mock_response)
    
    # Создаем мок для сессии
    mock_session = MagicMock()
    mock_session.post = mock_post
    
    # Мокируем ClientSession
    with patch('main.aiohttp.ClientSession', return_value=AsyncContextManager(mock_session)):
        result = await get_random_quote()
    
    # Проверяем, что возвращается строка с ошибкой
    assert result is not None
    assert '❌ Ошибка API: статус 404' in result
    assert result == '❌ Ошибка API: статус 404'


@pytest.mark.asyncio
async def test_get_random_quote_without_author():
    """Тест успешного запроса без автора"""
    # Мокируем успешный ответ от API без автора
    mock_response_data = {
        'quoteText': 'Цитата без автора',
        'quoteAuthor': ''
    }
    
    # Создаем мок для ответа
    mock_response = MagicMock()
    mock_response.status = 200
    mock_response.json = AsyncMock(return_value=mock_response_data)
    
    # Создаем мок для метода post, который возвращает асинхронный контекстный менеджер
    def mock_post(*args, **kwargs):
        return AsyncContextManager(mock_response)
    
    # Создаем мок для сессии
    mock_session = MagicMock()
    mock_session.post = mock_post
    
    # Мокируем ClientSession
    with patch('main.aiohttp.ClientSession', return_value=AsyncContextManager(mock_session)):
        result = await get_random_quote()
    
    # Проверяем, что результат содержит только цитату без автора
    assert '💬' in result
    assert 'Цитата без автора' in result
    assert result == '💬 Цитата без автора'

