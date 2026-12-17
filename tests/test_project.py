"""Проверки конфигурации, Maven, обхода и визуализации."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
from src.config import load_config
from src.repository import TestRepository, MavenRepository, parse_pom
from src.graph import build_graph, reverse_dependencies
from src.visual import plantuml

POM = b'''<project xmlns="http://maven.apache.org/POM/4.0.0">
<properties><lib.version>2.0</lib.version></properties>
<dependencies><dependency><groupId>g</groupId><artifactId>a</artifactId>
<version>${lib.version}</version></dependency>
<dependency><groupId>g</groupId><artifactId>b</artifactId>
<version>1</version><scope>test</scope></dependency></dependencies></project>'''


class ProjectTests(unittest.TestCase):
    """Тесты всех этапов."""

    def setUp(self):
        self.repo = TestRepository('examples/repository.json')

    def test_config(self):
        self.assertEqual(load_config('examples/a.json')['package'], 'A')

    def test_invalid_config(self):
        data = load_config('examples/a.json')
        invalid = dict(package='bad', repository='missing', test_mode='yes',
                       version='', max_depth=-1)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'config.json'
            for key, value in invalid.items():
                with self.subTest(key=key):
                    path.write_text(json.dumps(dict(data, **{key: value})))
                    with self.assertRaises(ValueError):
                        load_config(path)

    def test_pom(self):
        self.assertEqual(parse_pom(POM), ['g:a:2.0'])

    @patch('src.repository.urlopen')
    def test_maven(self, request):
        response = MagicMock()
        response.__enter__.return_value.read.return_value = POM
        request.return_value = response
        repo = MavenRepository('https://example.org')
        self.assertEqual(repo.dependencies('g:p:1'), ['g:a:2.0'])
        request.assert_called_once_with('https://example.org/g/p/1/p-1.pom',
                                        timeout=15)

    def test_cycle(self):
        graph = build_graph('A', self.repo.dependencies, 3)
        self.assertEqual(graph['C'], ['D', 'A'])
        self.assertEqual(set(graph), {'A', 'B', 'C', 'D'})

    def test_depth(self):
        graph = build_graph('A', self.repo.dependencies, 1)
        self.assertEqual(graph, {'A': ['B', 'C'], 'B': [], 'C': []})

    def test_shorter_path(self):
        graph = {'A': ['B', 'C'], 'B': ['C'], 'C': ['D'], 'D': []}
        self.assertEqual(build_graph('A', graph.get, 2)['C'], ['D'])

    def test_reverse(self):
        result = reverse_dependencies(self.repo.graph, 'D', 3)
        self.assertEqual(set(result), {'A', 'B', 'C', 'E'})

    def test_diagram(self):
        graph = build_graph('A', self.repo.dependencies, 3)
        result = plantuml(graph)
        self.assertIn('@startuml', result)
        self.assertIn('n0 --> n1', result)
        self.assertIn('@enduml', result)
