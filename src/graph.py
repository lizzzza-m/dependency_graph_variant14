"""Рекурсивный обход графа."""


def build_graph(root, dependencies, max_depth):
    """Построить граф DFS с ограничением глубины и защитой от циклов."""
    graph = {}
    visited = {}

    def visit(node, remaining):
        """Повторно раскрывать вершину только при большей глубине."""
        if node in visited and visited[node] >= remaining:
            return
        visited[node] = remaining
        graph.setdefault(node, [])
        if not remaining:
            return
        graph[node] = list(dict.fromkeys(dependencies(node)))
        for child in graph[node]:
            visit(child, remaining - 1)

    visit(root, max_depth)
    return graph


def reverse_graph(graph):
    """Поменять направление всех ребер."""
    result = {node: [] for node in graph}
    for parent, children in graph.items():
        for child in children:
            result.setdefault(child, []).append(parent)
    return result


def reverse_dependencies(graph, root, max_depth):
    """Найти прямых и транзитивных потребителей пакета."""
    reverse = reverse_graph(graph)
    found = build_graph(root, lambda node: reverse.get(node, []), max_depth)
    return [node for node in found if node != root]
