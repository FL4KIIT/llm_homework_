&#x20;Langflow AI Agent



AI-агент на базе Langflow, Ollama и MCP-сервера с долговременной памятью.



&#x20;Возможности



\- Генерация ответов с помощью Ollama.

\- Краткое содержание текста (summarize\_text).

\- Добавление информации в базу знаний (add\_knowledge).

\- Семантический поиск (search\_knowledge).

\- Сохранение фактов о пользователе (save\_user\_fact).

\- Получение профиля пользователя (get\_user\_profile).



&#x20;Технологии



\- Python

\- Langflow

\- Ollama

\- ChromaDB

\- FastMCP



&#x20;Настройка



1\. Установить зависимости из mcp\_server/requirements.txt.

2\. Установить Ollama и необходимые модели:

&#x20;  - qwen2.5:3b

&#x20;  - nomic-embed-text

3\. Создать файл .env на основе собственных настроек.

4\. Запустить MCP-сервер.



&#x20;Запуск MCP-сервера



Из корневой директории проекта:





python Langflow\_AI\_Agent/mcp\_server/server.py





MCP endpoint:



http://127.0.0.1:8001/mcp



&#x20;Хранение данных



\- ChromaDB: chroma\_data/

\- Память пользователя: memory/memory.json

