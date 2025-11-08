#!/usr/bin/env python3
"""
Скрипт для автоматического создания конфигурации nginx для проектов из /apps
Использование: sudo python3 create_nginx_config.py <project_name> <domain> <type> [port]
"""

import argparse
import os
import sys
import subprocess
from pathlib import Path
from typing import Optional, Tuple


class Colors:
    """ANSI цвета для терминала"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_success(message: str):
    """Вывести успешное сообщение"""
    print(f"{Colors.OKGREEN}✓{Colors.ENDC} {message}")


def print_error(message: str):
    """Вывести сообщение об ошибке"""
    print(f"{Colors.FAIL}✗{Colors.ENDC} {message}")


def print_warning(message: str):
    """Вывести предупреждение"""
    print(f"{Colors.WARNING}⚠{Colors.ENDC} {message}")


def print_info(message: str):
    """Вывести информационное сообщение"""
    print(f"{Colors.OKCYAN}ℹ{Colors.ENDC} {message}")


def check_root():
    """Проверить, что скрипт запущен от root"""
    if os.geteuid() != 0:
        print_error("Скрипт должен быть запущен с правами root (sudo)")
        sys.exit(1)


def validate_domain(domain: str) -> bool:
    """Проверить валидность доменного имени"""
    if not domain or len(domain) < 3:
        return False
    # Простая проверка формата домена
    if '.' not in domain:
        return False
    return True


def validate_port(port: str) -> bool:
    """Проверить валидность порта"""
    try:
        port_num = int(port)
        return 1 <= port_num <= 65535
    except ValueError:
        return False


def check_project_exists(project_path: Path) -> bool:
    """Проверить существование проекта"""
    return project_path.exists() and project_path.is_dir()


def check_build_folder(project_path: Path, project_type: str) -> Optional[str]:
    """Проверить наличие папки сборки для React проектов"""
    if project_type == "react":
        # Проверяем build и dist
        build_path = project_path / "build"
        dist_path = project_path / "dist"
        
        if build_path.exists() and build_path.is_dir():
            return "build"
        elif dist_path.exists() and dist_path.is_dir():
            return "dist"
        else:
            return None
    return None


def read_template(template_path: Path) -> str:
    """Прочитать шаблон конфигурации"""
    if not template_path.exists():
        raise FileNotFoundError(f"Шаблон {template_path} не найден")
    
    with open(template_path, 'r', encoding='utf-8') as f:
        return f.read()


def replace_template_vars(template: str, domain: str, project_name: str, 
                         port: Optional[str] = None, build_folder: Optional[str] = None) -> str:
    """Заменить переменные в шаблоне"""
    config = template.replace('DOMAIN_NAME', domain)
    config = config.replace('PROJECT_NAME', project_name)
    
    if port:
        config = config.replace('APP_PORT', port)
    
    if build_folder:
        config = config.replace('BUILD_FOLDER', build_folder)
    
    return config


def validate_nginx_config(config_file: Path) -> bool:
    """Проверить валидность конфигурации nginx"""
    try:
        result = subprocess.run(
            ['nginx', '-t', '-c', '/etc/nginx/nginx.conf'],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.returncode == 0
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return False


def check_ssl_certificate(domain: str) -> bool:
    """Проверить наличие SSL сертификата"""
    cert_path = Path(f"/etc/letsencrypt/live/{domain}/fullchain.pem")
    return cert_path.exists()


def create_symlink(config_file: Path, enabled_dir: Path) -> bool:
    """Создать симлинк в sites-enabled"""
    symlink_path = enabled_dir / config_file.name
    
    if symlink_path.exists() or symlink_path.is_symlink():
        if symlink_path.is_symlink():
            target = symlink_path.readlink()
            if target == config_file:
                print_info(f"Симлинк уже существует: {symlink_path}")
                return True
            else:
                print_warning(f"Симлинк существует, но указывает на другой файл: {target}")
                response = input("Перезаписать? (y/N): ").strip().lower()
                if response != 'y':
                    return False
                symlink_path.unlink()
        else:
            print_warning(f"Файл {symlink_path} уже существует")
            response = input("Перезаписать? (y/N): ").strip().lower()
            if response != 'y':
                return False
            symlink_path.unlink()
    
    try:
        symlink_path.symlink_to(config_file)
        print_success(f"Симлинк создан: {symlink_path}")
        return True
    except OSError as e:
        print_error(f"Не удалось создать симлинк: {e}")
        return False


def reload_nginx() -> bool:
    """Перезагрузить nginx"""
    try:
        result = subprocess.run(
            ['systemctl', 'reload', 'nginx'],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print_success("Nginx успешно перезагружен")
            return True
        else:
            print_error(f"Ошибка при перезагрузке nginx: {result.stderr}")
            return False
    except (subprocess.TimeoutExpired, FileNotFoundError) as e:
        print_error(f"Не удалось перезагрузить nginx: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Создание конфигурации nginx для проектов из /apps',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  sudo python3 create_nginx_config.py yaninav.ru yaninav.com nextjs 3000
  sudo python3 create_nginx_config.py my-app example.com react

Примечание:
  - project_name - имя папки проекта в /apps (может отличаться от домена)
  - domain - доменное имя
  - type - react или nextjs
  - port - порт для Next.js (обязательно для nextjs)
        """
    )
    
    parser.add_argument('project_name', help='Имя папки проекта в /apps (например, yaninav.ru)')
    parser.add_argument('domain', help='Доменное имя (например, yaninav.com)')
    parser.add_argument('type', choices=['react', 'nextjs'], help='Тип проекта: react или nextjs')
    parser.add_argument('port', nargs='?', default='3000', help='Порт для Next.js (по умолчанию: 3000)')
    parser.add_argument('--no-symlink', action='store_true', help='Не создавать симлинк в sites-enabled')
    parser.add_argument('--no-reload', action='store_true', help='Не перезагружать nginx после создания конфига')
    parser.add_argument('--force', action='store_true', help='Перезаписать существующий конфиг без подтверждения')
    
    args = parser.parse_args()
    
    # Проверка прав root
    check_root()
    
    # Валидация входных данных
    if not validate_domain(args.domain):
        print_error(f"Некорректное доменное имя: {args.domain}")
        sys.exit(1)
    
    if args.type == 'nextjs' and not validate_port(args.port):
        print_error(f"Некорректный порт: {args.port}")
        sys.exit(1)
    
    # Определение путей
    project_path = Path(f"/apps/{args.project_name}")
    config_file = Path(f"/etc/nginx/sites-available/{args.domain}")
    enabled_dir = Path("/etc/nginx/sites-enabled")
    templates_dir = Path("/etc/nginx/templates")
    
    # Проверка существования проекта
    if not check_project_exists(project_path):
        print_error(f"Проект {project_path} не найден!")
        sys.exit(1)
    
    print_success(f"Проект найден: {project_path}")
    
    # Проверка папки сборки для React
    build_folder = None
    if args.type == "react":
        build_folder = check_build_folder(project_path, args.type)
        if build_folder:
            print_success(f"Папка сборки найдена: {build_folder}")
        else:
            print_warning(f"Папка build или dist не найдена в {project_path}")
            print_info("Создайте build командой: cd {} && npm run build".format(project_path))
            # Продолжаем, но используем build по умолчанию
            build_folder = "build"
    
    # Выбор шаблона
    if args.type == "react":
        template_path = templates_dir / "react-template.conf"
    else:
        template_path = templates_dir / "nextjs-template.conf"
    
    # Проверка существования шаблона
    if not template_path.exists():
        print_error(f"Шаблон {template_path} не найден!")
        sys.exit(1)
    
    # Проверка существующего конфига
    if config_file.exists() and not args.force:
        print_warning(f"Конфигурация {config_file} уже существует")
        response = input("Перезаписать? (y/N): ").strip().lower()
        if response != 'y':
            print_info("Операция отменена")
            sys.exit(0)
    
    # Чтение и обработка шаблона
    try:
        template = read_template(template_path)
        config = replace_template_vars(
            template, 
            args.domain, 
            args.project_name,
            args.port if args.type == "nextjs" else None,
            build_folder
        )
    except Exception as e:
        print_error(f"Ошибка при обработке шаблона: {e}")
        sys.exit(1)
    
    # Сохранение конфигурации
    try:
        # Создаем директорию, если не существует
        config_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_file, 'w', encoding='utf-8') as f:
            f.write(config)
        
        print_success(f"Конфигурация создана: {config_file}")
    except Exception as e:
        print_error(f"Не удалось создать конфигурацию: {e}")
        sys.exit(1)
    
    # Вывод информации
    print("\n" + Colors.BOLD + "Информация о конфигурации:" + Colors.ENDC)
    print(f"  Проект: {project_path}")
    print(f"  Домен: {args.domain}")
    print(f"  Тип: {args.type}")
    if args.type == "nextjs":
        print(f"  Порт: {args.port}")
    if build_folder:
        print(f"  Папка сборки: {build_folder}")
    
    # Проверка SSL сертификата
    print()
    if check_ssl_certificate(args.domain):
        print_success(f"SSL сертификат найден для {args.domain}")
    else:
        print_warning(f"SSL сертификат не найден для {args.domain}")
        print_info(f"Создайте сертификат: sudo certbot certonly --nginx -d {args.domain} -d www.{args.domain}")
    
    # Создание симлинка
    if not args.no_symlink:
        print()
        if create_symlink(config_file, enabled_dir):
            # Проверка конфигурации nginx
            print()
            print_info("Проверка конфигурации nginx...")
            if validate_nginx_config(config_file):
                print_success("Конфигурация nginx валидна")
                
                # Перезагрузка nginx
                if not args.no_reload:
                    print()
                    reload_nginx()
            else:
                print_error("Конфигурация nginx невалидна!")
                print_info("Проверьте конфигурацию вручную: sudo nginx -t")
                sys.exit(1)
        else:
            print_warning("Симлинк не создан. Создайте вручную:")
            print(f"  sudo ln -s {config_file} {enabled_dir / config_file.name}")
    else:
        print()
        print_info("Создайте симлинк вручную:")
        print(f"  sudo ln -s {config_file} {enabled_dir / config_file.name}")
    
    # Финальные инструкции
    if args.no_reload:
        print()
        print_info("Следующие шаги:")
        print("  1. Проверьте конфигурацию: sudo nginx -t")
        print("  2. Перезагрузите nginx: sudo systemctl reload nginx")
    
    print()
    print_success("Готово!")


if __name__ == "__main__":
    main()

