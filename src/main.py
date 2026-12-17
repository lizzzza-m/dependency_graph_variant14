"""Командная строка для пяти этапов работы."""
import argparse
import json
import sys
import tkinter as tk
import xml.etree.ElementTree as ET
from src.config import load_config
from src.graph import build_graph, reverse_dependencies
from src.repository import MavenRepository, TestRepository
from src.visual import save_diagram, show_graph

STAGES = (1, 2, 3, 4, 5)
CONFIG, DIRECT, GRAPH, REVERSE, VISUAL = STAGES


def arguments():
    """Прочитать аргументы CLI."""
    parser = argparse.ArgumentParser(description='Граф зависимостей')
    parser.add_argument('--config', default='examples/a.json')
    parser.add_argument('--stage', type=int, choices=STAGES, default=VISUAL)
    parser.add_argument('--output', default='graph.puml')
    parser.add_argument('--no-gui', action='store_true')
    return parser.parse_args()


def run(args):
    """Выполнить выбранный этап."""
    config = load_config(args.config)
    if args.stage == CONFIG:
        for key, value in config.items():
            print(f'{key} = {value}')
        return
    root = config['package']
    depth = config['max_depth']
    if config['test_mode']:
        repo = TestRepository(config['repository'])
        if root not in repo.graph:
            raise ValueError('Пакет отсутствует в тестовом репозитории')
    else:
        repo = MavenRepository(config['repository'])
        root += ':' + config['version']
    if args.stage == DIRECT:
        print(json.dumps(repo.dependencies(root), ensure_ascii=False))
        return
    graph = build_graph(root, repo.dependencies, depth)
    if args.stage == REVERSE:
        source = repo.graph if config['test_mode'] else graph
        print(reverse_dependencies(source, root, depth))
        return
    print(json.dumps(graph, ensure_ascii=False, indent=2))
    if args.stage == VISUAL:
        save_diagram(graph, args.output)
        if not args.no_gui:
            show_graph(graph)


def main():
    """Запустить приложение с обработкой ошибок."""
    try:
        run(arguments())
    except (OSError, ValueError, ET.ParseError, tk.TclError) as error:
        print(f'Ошибка: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
