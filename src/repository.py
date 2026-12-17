"""Получение зависимостей из JSON или Maven POM."""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import urlopen

TIMEOUT = 15


class TestRepository:
    """Локальный граф с именами A-Z."""

    def __init__(self, path):
        self.graph = json.loads(Path(path).read_text(encoding='utf-8'))
        if not isinstance(self.graph, dict):
            raise ValueError('Ожидается объект JSON')
        for name, deps in self.graph.items():
            if not isinstance(deps, list):
                raise ValueError('Зависимости должны быть списком')
            for item in [name] + deps:
                if not isinstance(item, str):
                    raise ValueError('Имя должно быть строкой')
                if not re.fullmatch('[A-Z]+', item):
                    raise ValueError('Имена пакетов должны содержать A-Z')

    def dependencies(self, package):
        """Вернуть соседей вершины."""
        return self.graph.get(package, [])


class MavenRepository:
    """Загрузить POM напрямую, без Maven и сторонних библиотек."""

    def __init__(self, url):
        self.url = url.rstrip('/')
        self.cache = {}

    def dependencies(self, package):
        """Вернуть зависимости конкретной версии."""
        if package not in self.cache:
            group, artifact, version = package.split(':')
            group_path = group.replace('.', '/')
            name = f'{artifact}-{version}.pom'
            url = f'{self.url}/{group_path}/{artifact}/{version}/{name}'
            with urlopen(url, timeout=TIMEOUT) as response:
                self.cache[package] = parse_pom(response.read())
        return self.cache[package]


def parse_pom(content):
    """Разобрать прямые compile/runtime зависимости и свойства POM."""
    root = ET.fromstring(content)
    for element in root.iter():
        element.tag = element.tag.split('}')[-1]
    props = {child.tag: child.text for child in root.findall('properties/*')}
    for key in ('groupId', 'artifactId', 'version'):
        props['project.' + key] = root.findtext(key) or root.findtext(
            'parent/' + key, '')
    managed = {}
    for dep in root.findall('dependencyManagement/dependencies/dependency'):
        managed[dep_key(dep, props)] = resolve(dep.findtext('version'), props)
    result = []
    for dep in root.findall('dependencies/dependency'):
        if dep.findtext('scope', 'compile') not in ('compile', 'runtime'):
            continue
        if dep.findtext('optional', 'false') == 'true':
            continue
        key = dep_key(dep, props)
        version = resolve(dep.findtext('version'), props) or managed.get(key)
        if not version or '${' in version or version.startswith(('[', '(')):
            raise ValueError('Не поддерживается версия зависимости ' + key)
        result.append(key + ':' + version)
    return result


def resolve(value, props):
    """Подставить свойства вида ${name}."""
    if not value:
        return ''
    return re.sub(r'\$\{([^}]+)\}', lambda m: props.get(m[1]) or m[0], value)


def dep_key(dep, props):
    """Получить координаты зависимости без версии."""
    group = resolve(dep.findtext('groupId'), props)
    artifact = resolve(dep.findtext('artifactId'), props)
    return group + ':' + artifact
