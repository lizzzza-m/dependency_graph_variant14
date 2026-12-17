"""Формирование PlantUML и отображение графа."""
import json
import tkinter as tk
import math
from pathlib import Path


def plantuml(graph):
    """Сформировать описание диаграммы."""
    names = {node: f'n{i}' for i, node in enumerate(graph)}
    lines = ['@startuml', 'left to right direction']
    for node, alias in names.items():
        lines.append(f'rectangle {json.dumps(node)} as {alias}')
    for node, children in graph.items():
        for child in children:
            lines.append(f'{names[node]} --> {names[child]}')
    return '\n'.join(lines + ['@enduml']) + '\n'


def positions(graph):
    """Разместить вершины по окружности."""
    count = max(len(graph), 1)
    radius = max(220, count * 30)
    center = radius + 150
    result = {}
    for index, node in enumerate(graph):
        angle = math.tau * index / count
        result[node] = (center + radius * math.cos(angle),
                        center + radius * math.sin(angle))
    return result, center * 2


def show_graph(graph):
    """Отобразить тот же граф в окне Tkinter."""
    root = tk.Tk()
    root.title('Граф зависимостей Maven')
    points, size = positions(graph)
    canvas = tk.Canvas(root, width=min(size, 1000), height=min(size, 700),
                       bg='white', scrollregion=(0, 0, size, size))
    canvas.pack(fill='both', expand=True)
    for node, children in graph.items():
        for child in children:
            draw_edge(canvas, points[node], points[child])
    for node, (x, y) in points.items():
        canvas.create_rectangle(x-105, y-25, x+105, y+25, fill='#dbeafe')
        canvas.create_text(x, y, text=node, width=205)
    root.mainloop()


def draw_edge(canvas, start, end):
    """Нарисовать направленное ребро, включая петлю."""
    x, y = start
    if start == end:
        canvas.create_line(x, y-25, x+70, y-65, x+105, y,
                           arrow='last', smooth=True)
        return
    dx, dy = end[0]-x, end[1]-y
    ratio = min(105/max(abs(dx), 1), 25/max(abs(dy), 1), 0.4)
    canvas.create_line(x+dx*ratio, y+dy*ratio,
                       end[0]-dx*ratio, end[1]-dy*ratio, arrow='last')


def save_diagram(graph, path):
    """Записать PlantUML в текстовый файл."""
    Path(path).write_text(plantuml(graph), encoding='utf-8')
