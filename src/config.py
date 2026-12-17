"""Чтение и проверка настроек."""
import json
import re
from pathlib import Path
from urllib.parse import urlparse

MAX_DEPTH = 100
MIN_DEPTH = 0
FIELDS = ('package', 'repository', 'test_mode', 'version', 'max_depth')


def load_config(path):
    """Загрузить JSON и проверить все параметры."""
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    if not isinstance(data, dict) or set(data) != set(FIELDS):
        raise ValueError('Ожидаются параметры: ' + ', '.join(FIELDS))
    for key in ('package', 'repository', 'version'):
        if not isinstance(data[key], str) or not data[key].strip():
            raise ValueError('Некорректный параметр: ' + key)
    if type(data['test_mode']) is not bool:
        raise ValueError('test_mode должен быть bool')
    depth = data['max_depth']
    if type(depth) is not int or not MIN_DEPTH <= depth <= MAX_DEPTH:
        raise ValueError('max_depth: целое число от 0 до 100')
    validate_source(data)
    return data


def validate_source(data):
    """Проверить имя, версию и источник пакетов."""
    if not re.fullmatch(r'[\w.\-]+', data['version']):
        raise ValueError('Некорректная версия')
    if data['test_mode']:
        if not re.fullmatch(r'[A-Z]+', data['package']):
            raise ValueError('Имя тестового пакета: A-Z')
        if not Path(data['repository']).is_file():
            raise ValueError('Тестовый репозиторий не найден')
        return
    if not re.fullmatch(r'[\w.\-]+:[\w.\-]+', data['package']):
        raise ValueError('Имя пакета: groupId:artifactId')
    url = urlparse(data['repository'])
    if url.scheme not in ('http', 'https') or not url.netloc:
        raise ValueError('Некорректный URL репозитория')
