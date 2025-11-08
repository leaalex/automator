# Подробный отчет о конфигурации Nginx

**Дата создания:** 2025-11-07  
**Версия Nginx:** 1.18.0 (Ubuntu)  
**Статус сервиса:** Active (running) с 2025-08-27

---

## Содержание

1. [Общая информация](#общая-информация)
2. [Структура директорий](#структура-директорий)
3. [Основной конфигурационный файл](#основной-конфигурационный-файл)
4. [Активные сайты](#активные-сайты)
5. [Шаблоны конфигураций](#шаблоны-конфигураций)
6. [Скрипты автоматизации](#скрипты-автоматизации)
7. [Дополнительные настройки](#дополнительные-настройки)
8. [Рекомендации](#рекомендации)

---

## Общая информация

### Версия и статус

- **Версия Nginx:** 1.18.0 (Ubuntu)
- **Статус сервиса:** Active (running)
- **Дата запуска:** 2025-08-27 06:37:58 MSK
- **Автозапуск:** Включен (enabled)

### Основные пути

- **Конфигурация:** `/etc/nginx/`
- **Основной конфиг:** `/etc/nginx/nginx.conf`
- **Доступные сайты:** `/etc/nginx/sites-available/`
- **Активные сайты:** `/etc/nginx/sites-enabled/`
- **Шаблоны:** `/etc/nginx/templates/`
- **Сниппеты:** `/etc/nginx/snippets/`
- **Логи:** `/var/log/nginx/`

---

## Структура директорий

```
/etc/nginx/
├── nginx.conf                    # Основной конфигурационный файл
├── nginx.conf.backup             # Резервная копия основного конфига
├── README-APPS.md                # Документация по настройке проектов
├── conf.d/                       # Дополнительные конфигурации (пусто)
├── sites-available/              # Доступные конфигурации сайтов
│   ├── default                   # Конфигурация по умолчанию
│   ├── default.save              # Сохраненная копия default
│   ├── urrus.pro                 # Конфигурация для urrus.pro
│   └── yaninav.com               # Конфигурация для yaninav.com
├── sites-enabled/                # Активные конфигурации (симлинки)
│   ├── urrus.pro -> /etc/nginx/sites-available/urrus.pro
│   └── yaninav.com -> /etc/nginx/sites-available/yaninav.com
├── templates/                    # Шаблоны для создания конфигураций
│   ├── react-template.conf       # Шаблон для React проектов
│   └── nextjs-template.conf      # Шаблон для Next.js проектов
├── snippets/                     # Переиспользуемые сниппеты
│   ├── fastcgi-php.conf          # Настройки FastCGI для PHP
│   └── snakeoil.conf             # Конфигурация для самоподписанных сертификатов
├── modules-available/            # Доступные модули
├── modules-enabled/              # Включенные модули
└── [стандартные файлы nginx]
    ├── fastcgi.conf
    ├── fastcgi_params
    ├── mime.types
    ├── proxy_params
    └── uwsgi_params
```

---

## Основной конфигурационный файл

### `/etc/nginx/nginx.conf`

#### Основные настройки процесса

- **Пользователь:** `www-data`
- **Рабочие процессы:** `auto` (автоматическое определение)
- **PID файл:** `/run/nginx.pid`
- **Модули:** Загружаются из `/etc/nginx/modules-enabled/*.conf`

#### Настройки событий (events)

```nginx
events {
    worker_connections 768;
    multi_accept on;
}
```

#### HTTP настройки

**Базовые настройки:**
- `sendfile on` - Использование sendfile для эффективной передачи файлов
- `tcp_nopush on` - Оптимизация TCP пакетов
- `tcp_nodelay on` - Отключение задержки Nagle
- `keepalive_timeout 65` - Таймаут keepalive соединений
- `types_hash_max_size 2048` - Максимальный размер хеш-таблицы типов
- `server_tokens off` - Скрытие версии nginx в заголовках
- `server_names_hash_bucket_size 64` - Размер bucket для хеша имен серверов

**Логирование:**
- Access log: `/var/log/nginx/access.log`
- Error log: `/var/log/nginx/error.log`

**Gzip сжатие:**
- Включено (`gzip on`)
- Уровень сжатия: 6
- Минимальная длина: 256 байт
- Типы файлов для сжатия:
  - Текстовые файлы (plain, css, xml, javascript)
  - JSON, JavaScript приложения
  - XML/RSS/Atom
  - SVG изображения
  - Шрифты (TTF, OTF, WOFF, WOFF2)

**Подключение конфигураций сайтов:**
```nginx
include /etc/nginx/conf.d/*.conf;
include /etc/nginx/sites-enabled/*;
```

---

## Активные сайты

### 1. yaninav.com

**Тип проекта:** Next.js  
**Путь проекта:** `/apps/yaninav.ru` (название папки отличается от домена)  
**Порт приложения:** 3000  
**Статус:** Активен (симлинк создан)

**Конфигурация:**
- **SSL:** Let's Encrypt сертификат
- **Проксирование:** На `http://localhost:3000`
- **Заголовки безопасности:** HSTS, X-Frame-Options, X-Content-Type-Options, X-XSS-Protection
- **Логи:**
  - Access: `/var/log/nginx/yaninav.com-access.log`
  - Error: `/var/log/nginx/yaninav.com-error.log`
- **Максимальный размер загрузки:** 20M
- **HTTP → HTTPS:** Редирект с порта 80 на 443

**Особенности:**
- Поддержка WebSocket (upgrade headers)
- Длительный таймаут чтения (86400 секунд)
- Проксирование всех необходимых заголовков

### 2. urrus.pro

**Тип проекта:** React + Vite  
**Путь проекта:** `/apps/urrus.pro`  
**Папка сборки:** `dist/`  
**Статус:** Активен (симлинк создан)

**Конфигурация:**
- **SSL:** Let's Encrypt сертификат
- **Корневая директория:** `/apps/urrus.pro/dist`
- **Заголовки безопасности:** HSTS, X-Frame-Options, X-Content-Type-Options, X-XSS-Protection
- **Логи:**
  - Access: `/var/log/nginx/urrus.pro-access.log`
  - Error: `/var/log/nginx/urrus.pro-error.log`
- **Максимальный размер загрузки:** 20M
- **HTTP → HTTPS:** Редирект с порта 80 на 443

**Особенности:**
- Статическая отдача файлов
- SPA роутинг через `try_files $uri $uri/ /index.html`
- Кеширование статических ресурсов (1 год)
  - JS, CSS, изображения, шрифты
  - Cache-Control: "public, immutable"

---

## Шаблоны конфигураций

### React Template (`/etc/nginx/templates/react-template.conf`)

Шаблон для создания конфигураций React/Vite проектов.

**Параметры для замены:**
- `DOMAIN_NAME` - доменное имя
- `PROJECT_NAME` - имя папки проекта из `/apps`
- `BUILD_FOLDER` - папка со сборкой (`build` для CRA или `dist` для Vite)

**Особенности:**
- Статическая отдача файлов
- SPA роутинг
- Кеширование статических ресурсов
- SSL через Let's Encrypt
- Редирект HTTP → HTTPS

### Next.js Template (`/etc/nginx/templates/nextjs-template.conf`)

Шаблон для создания конфигураций Next.js проектов.

**Параметры для замены:**
- `DOMAIN_NAME` - доменное имя
- `PROJECT_NAME` - имя папки проекта из `/apps`
- `APP_PORT` - порт, на котором запущен Next.js

**Особенности:**
- Проксирование на локальный порт
- Поддержка WebSocket
- SSL через Let's Encrypt
- Редирект HTTP → HTTPS
- Длительный таймаут чтения

---

## Скрипты автоматизации

### `create-nginx-config`

**Расположение:** `/usr/local/bin/create-nginx-config`  
**Права доступа:** Исполняемый файл (требует sudo)

#### Описание

Скрипт для автоматического создания конфигурации nginx для проектов из `/apps`.

#### Синтаксис

```bash
sudo create-nginx-config <project_name> <domain> <type> [port]
```

**Параметры:**
- `project_name` - имя папки проекта в `/apps` (может отличаться от домена)
- `domain` - доменное имя
- `type` - тип проекта: `react` или `nextjs`
- `port` - порт для Next.js (обязательно для `nextjs`, опционально для `react`)

#### Примеры использования

**Для React проекта:**
```bash
sudo create-nginx-config my-react-app example.com react
```

**Для Next.js проекта:**
```bash
sudo create-nginx-config yaninav.ru yaninav.com nextjs 3000
# Проект в папке /apps/yaninav.ru, домен yaninav.com, порт 3000
```

#### Функциональность

1. **Проверка параметров:**
   - Валидация количества аргументов
   - Проверка существования проекта в `/apps/<project_name>`
   - Проверка типа проекта (react/nextjs)
   - Для Next.js - проверка наличия порта

2. **Выбор шаблона:**
   - React: `/etc/nginx/templates/react-template.conf`
   - Next.js: `/etc/nginx/templates/nextjs-template.conf`

3. **Создание конфигурации:**
   - Замена плейсхолдеров в шаблоне:
     - `DOMAIN_NAME` → домен
     - `PROJECT_NAME` → имя проекта
     - `APP_PORT` → порт (для Next.js)
   - Сохранение в `/etc/nginx/sites-available/<domain>`

4. **Инструкции:**
   - Вывод информации о созданной конфигурации
   - Инструкции по дальнейшим шагам:
     - Проверка SSL сертификата
     - Создание симлинка
     - Проверка конфигурации
     - Перезагрузка nginx

#### Код скрипта

Скрипт использует `sed` для замены плейсхолдеров в шаблонах и создает конфигурационный файл с правильными параметрами.

---

## Дополнительные настройки

### FastCGI настройки

**Файлы:**
- `/etc/nginx/fastcgi.conf` - основные параметры FastCGI
- `/etc/nginx/snippets/fastcgi-php.conf` - настройки для PHP

**Использование:** Для PHP приложений (если будут добавлены в будущем)

### SSL настройки

**Let's Encrypt:**
- Сертификаты хранятся в `/etc/letsencrypt/live/<domain>/`
- Конфигурация SSL подключается через `/etc/letsencrypt/options-ssl-nginx.conf`
- DH параметры: `/etc/letsencrypt/ssl-dhparams.pem`

**Самоподписанные сертификаты:**
- Шаблон в `/etc/nginx/snippets/snakeoil.conf`
- **Внимание:** Не использовать в production!

### Модули

- **Доступные модули:** `/etc/nginx/modules-available/`
- **Включенные модули:** `/etc/nginx/modules-enabled/`

---

## Рекомендации

### Безопасность

1. ✅ **Скрытие версии nginx:** `server_tokens off` - настроено
2. ✅ **SSL/TLS:** Все сайты используют Let's Encrypt сертификаты
3. ✅ **Заголовки безопасности:** HSTS, X-Frame-Options и др. настроены
4. ✅ **HTTP → HTTPS редирект:** Настроен для всех сайтов

### Производительность

1. ✅ **Gzip сжатие:** Включено и настроено
2. ✅ **Sendfile:** Включен для эффективной передачи файлов
3. ✅ **Кеширование:** Настроено для статических ресурсов React проектов
4. ⚠️ **Worker connections:** 768 - можно увеличить при необходимости

### Мониторинг

1. **Логи:** Каждый сайт имеет отдельные логи доступа и ошибок
2. **Расположение логов:** `/var/log/nginx/<domain>-access.log` и `error.log`

### Управление конфигурациями

1. **Использование скрипта:** Рекомендуется использовать `create-nginx-config` для создания новых конфигураций
2. **Шаблоны:** Использовать шаблоны из `/etc/nginx/templates/` для единообразия
3. **Симлинки:** Всегда создавать симлинки в `sites-enabled/` вместо прямого редактирования

### Порты для Next.js проектов

Рекомендуется использовать разные порты для каждого Next.js проекта:
- Первый проект: 3000
- Второй проект: 3001
- Третий проект: 3002
- И так далее

### Резервное копирование

- ✅ **Основной конфиг:** Есть резервная копия `nginx.conf.backup`
- ⚠️ **Конфигурации сайтов:** Рекомендуется создать систему резервного копирования

---

## Важные замечания

1. **Имена папок и домены могут не совпадать:**
   - Доменное имя: `yaninav.com`
   - Папка проекта: `/apps/yaninav.ru`
   - Это нормально и поддерживается скриптом

2. **Типы проектов:**
   - **React/Vite:** Статические файлы из `build/` или `dist/`
   - **Next.js:** Требует запущенный процесс Node.js на указанном порту

3. **SSL сертификаты:**
   - Должны быть созданы до активации конфигурации
   - Используется Let's Encrypt через certbot

---

## Команды для управления

### Проверка конфигурации
```bash
sudo nginx -t
```

### Перезагрузка nginx
```bash
sudo systemctl reload nginx
```

### Перезапуск nginx
```bash
sudo systemctl restart nginx
```

### Статус nginx
```bash
sudo systemctl status nginx
```

### Просмотр логов
```bash
# Общие логи
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Логи конкретного сайта
sudo tail -f /var/log/nginx/<domain>-access.log
sudo tail -f /var/log/nginx/<domain>-error.log
```

---

## Заключение

Конфигурация nginx настроена правильно и следует лучшим практикам:
- ✅ Безопасность (SSL, заголовки безопасности)
- ✅ Производительность (gzip, кеширование)
- ✅ Автоматизация (скрипт создания конфигураций)
- ✅ Документация (README-APPS.md)
- ✅ Структурированность (шаблоны, сниппеты)

Система готова к добавлению новых проектов через скрипт `create-nginx-config`.

