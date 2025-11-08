#!/bin/bash
# Скрипт для автоматического создания конфигурации nginx для проектов из /apps
# Использование: sudo create-nginx-config <project_name> <domain> <type> <port>
# project_name - имя папки проекта в /apps (может отличаться от домена)
# domain - доменное имя
# type: react или nextjs
# port: порт для Next.js (для React не используется)

if [ "$#" -lt 3 ]; then
    echo "Использование: sudo create-nginx-config <project_name> <domain> <type> [port]"
    echo "  project_name - имя папки проекта в /apps (например, yaninav.ru)"
    echo "  domain - доменное имя (например, yaninav.com)"
    echo "  type - react или nextjs"
    echo "  port - порт для Next.js (обязательно для nextjs, например 3000)"
    echo ""
    echo "Пример:"
    echo "  sudo create-nginx-config yaninav.ru yaninav.com nextjs 3000"
    echo "  (проект в папке /apps/yaninav.ru, домен yaninav.com)"
    exit 1
fi

PROJECT_NAME=$1
DOMAIN=$2
TYPE=$3
PORT=${4:-3000}

PROJECT_PATH="/apps/$PROJECT_NAME"
CONFIG_FILE="/etc/nginx/sites-available/$DOMAIN"

# Проверка существования проекта
if [ ! -d "$PROJECT_PATH" ]; then
    echo "Ошибка: Проект $PROJECT_PATH не найден!"
    exit 1
fi

# Проверка типа проекта
if [ "$TYPE" != "react" ] && [ "$TYPE" != "nextjs" ]; then
    echo "Ошибка: Тип должен быть 'react' или 'nextjs'"
    exit 1
fi

# Для Next.js проверка порта
if [ "$TYPE" == "nextjs" ] && [ -z "$PORT" ]; then
    echo "Ошибка: Для Next.js необходимо указать порт!"
    exit 1
fi

# Выбор шаблона
if [ "$TYPE" == "react" ]; then
    TEMPLATE="/etc/nginx/templates/react-template.conf"
    # Проверка наличия build папки
    if [ ! -d "$PROJECT_PATH/build" ]; then
        echo "Предупреждение: Папка build не найдена в $PROJECT_PATH"
        echo "Создайте build командой: cd $PROJECT_PATH && npm run build"
    fi
else
    TEMPLATE="/etc/nginx/templates/nextjs-template.conf"
fi

# Проверка существования шаблона
if [ ! -f "$TEMPLATE" ]; then
    echo "Ошибка: Шаблон $TEMPLATE не найден!"
    exit 1
fi

# Создание конфигурации из шаблона
if [ "$TYPE" == "react" ]; then
    sed -e "s/DOMAIN_NAME/$DOMAIN/g" \
        -e "s/PROJECT_NAME/$PROJECT_NAME/g" \
        "$TEMPLATE" > "$CONFIG_FILE"
else
    sed -e "s/DOMAIN_NAME/$DOMAIN/g" \
        -e "s/PROJECT_NAME/$PROJECT_NAME/g" \
        -e "s/APP_PORT/$PORT/g" \
        "$TEMPLATE" > "$CONFIG_FILE"
fi

echo "Конфигурация создана: $CONFIG_FILE"
echo "  Проект: $PROJECT_PATH"
echo "  Домен: $DOMAIN"
echo "  Тип: $TYPE"
if [ "$TYPE" == "nextjs" ]; then
    echo "  Порт: $PORT"
fi
echo ""
echo "Следующие шаги:"
echo "1. Убедитесь, что SSL сертификат существует для $DOMAIN"
echo "2. Создайте симлинк: sudo ln -s $CONFIG_FILE /etc/nginx/sites-enabled/"
echo "3. Проверьте конфигурацию: sudo nginx -t"
echo "4. Перезагрузите nginx: sudo systemctl reload nginx"
