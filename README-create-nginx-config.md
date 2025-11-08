# Скрипты для создания конфигурации Nginx

Два варианта скрипта для автоматического создания конфигурации nginx:
- **Bash версия**: `create-nginx-config.sh` (оригинальная)
- **Python версия**: `create_nginx_config.py` (улучшенная)

---

## Python версия (рекомендуется)

### Преимущества

✅ **Улучшенная валидация**
- Проверка валидности доменного имени
- Проверка валидности порта
- Валидация конфигурации nginx перед применением

✅ **Автоматизация**
- Автоматическое создание симлинка
- Автоматическая проверка конфигурации
- Автоматическая перезагрузка nginx

✅ **Улучшенная обработка ошибок**
- Цветной вывод для лучшей читаемости
- Подробные сообщения об ошибках
- Проверка существующих конфигов

✅ **Дополнительные функции**
- Проверка SSL сертификата
- Автоматическое определение папки сборки (build/dist)
- Интерактивные подтверждения

### Установка

```bash
# Скопировать скрипт в /usr/local/bin
sudo cp /apps/docs/create_nginx_config.py /usr/local/bin/
sudo chmod +x /usr/local/bin/create_nginx_config.py

# Создать симлинк (опционально)
sudo ln -s /usr/local/bin/create_nginx_config.py /usr/local/bin/create-nginx-config-py
```

### Использование

#### Базовое использование

**Для Next.js проекта:**
```bash
sudo python3 /usr/local/bin/create_nginx_config.py yaninav.ru yaninav.com nextjs 3000
```

**Для React проекта:**
```bash
sudo python3 /usr/local/bin/create_nginx_config.py my-app example.com react
```

#### Опции

```bash
# Показать справку
python3 create_nginx_config.py --help

# Не создавать симлинк автоматически
sudo python3 create_nginx_config.py project domain react --no-symlink

# Не перезагружать nginx после создания
sudo python3 create_nginx_config.py project domain nextjs 3000 --no-reload

# Перезаписать существующий конфиг без подтверждения
sudo python3 create_nginx_config.py project domain react --force
```

### Примеры

**Пример 1: Создание конфигурации для Next.js**
```bash
sudo python3 create_nginx_config.py yaninav.ru yaninav.com nextjs 3000
```

**Пример 2: Создание конфигурации для React**
```bash
sudo python3 create_nginx_config.py urrus.pro urrus.pro react
```

**Пример 3: Создание без автоматической перезагрузки**
```bash
sudo python3 create_nginx_config.py my-app example.com nextjs 3001 --no-reload
```

### Что делает скрипт

1. ✅ Проверяет права root
2. ✅ Валидирует входные данные (домен, порт)
3. ✅ Проверяет существование проекта
4. ✅ Определяет папку сборки для React (build/dist)
5. ✅ Читает шаблон конфигурации
6. ✅ Заменяет переменные в шаблоне
7. ✅ Сохраняет конфигурацию
8. ✅ Проверяет наличие SSL сертификата
9. ✅ Создает симлинк в sites-enabled
10. ✅ Валидирует конфигурацию nginx
11. ✅ Перезагружает nginx

---

## Bash версия (оригинальная)

### Использование

```bash
sudo create-nginx-config <project_name> <domain> <type> [port]
```

**Примеры:**
```bash
# Next.js
sudo create-nginx-config yaninav.ru yaninav.com nextjs 3000

# React
sudo create-nginx-config my-app example.com react
```

### Что делает скрипт

1. ✅ Проверяет параметры
2. ✅ Проверяет существование проекта
3. ✅ Выбирает шаблон
4. ✅ Создает конфигурацию из шаблона
5. ⚠️ Выводит инструкции для ручных шагов

**Ручные шаги после выполнения:**
- Создать симлинк
- Проверить конфигурацию
- Перезагрузить nginx

---

## Сравнение версий

| Функция | Bash версия | Python версия |
|---------|-------------|---------------|
| **Валидация входных данных** | Базовая | Расширенная |
| **Проверка конфигурации nginx** | ❌ | ✅ |
| **Автоматическое создание симлинка** | ❌ | ✅ |
| **Автоматическая перезагрузка nginx** | ❌ | ✅ |
| **Проверка SSL сертификата** | ❌ | ✅ |
| **Автоопределение папки сборки** | ❌ | ✅ |
| **Цветной вывод** | ❌ | ✅ |
| **Интерактивные подтверждения** | ❌ | ✅ |
| **Зависимости** | Только bash | Python 3 |
| **Скорость выполнения** | Быстрее | Немного медленнее |

---

## Рекомендации

### Когда использовать Python версию

✅ **Рекомендуется использовать**, если:
- Нужна автоматизация всех шагов
- Важна валидация конфигурации
- Хотите меньше ручных действий
- Нужна лучшая обработка ошибок

### Когда использовать Bash версию

✅ **Можно использовать**, если:
- Нужна максимальная скорость
- Минимум зависимостей
- Простые задачи
- Нет Python 3 на сервере

---

## Требования

### Python версия

- **Python 3.6+** (обычно уже установлен на Ubuntu)
- **Права root** (sudo)

### Bash версия

- **Bash** (обычно уже установлен)
- **Права root** (sudo)

---

## Устранение проблем

### Python версия

**Проблема: "python3: command not found"**
```bash
# Установить Python 3
sudo apt update
sudo apt install python3
```

**Проблема: "Permission denied"**
```bash
# Запустить с sudo
sudo python3 create_nginx_config.py ...
```

**Проблема: "Шаблон не найден"**
```bash
# Проверить наличие шаблонов
ls -la /etc/nginx/templates/
```

### Bash версия

**Проблема: "command not found"**
```bash
# Проверить расположение скрипта
which create-nginx-config

# Если не найден, добавить в PATH или использовать полный путь
sudo /usr/local/bin/create-nginx-config ...
```

---

## Миграция с Bash на Python

Если вы использовали bash-версию, Python-версия полностью совместима:

```bash
# Было (bash)
sudo create-nginx-config yaninav.ru yaninav.com nextjs 3000

# Стало (Python)
sudo python3 create_nginx_config.py yaninav.ru yaninav.com nextjs 3000
```

Все параметры и логика работы идентичны, но Python-версия делает больше автоматически.

---

## Дополнительная информация

- **Шаблоны конфигураций**: `/etc/nginx/templates/`
- **Конфигурации сайтов**: `/etc/nginx/sites-available/`
- **Активные сайты**: `/etc/nginx/sites-enabled/`
- **Документация**: `/etc/nginx/README-APPS.md`

---

## Лицензия

Скрипты предоставляются "как есть" для использования в вашей инфраструктуре.

