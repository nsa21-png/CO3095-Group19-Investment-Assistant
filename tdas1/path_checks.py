"""Replay symbolic witnesses and verify concolic branch flips."""

import ast
import inspect
import json
from pathlib import Path


def _traced(function, events):
    """Instrument a private copy. Never patch the imported function."""
    tree = ast.parse(inspect.getsource(function))
    index = 0

    def mark(expr):
        nonlocal index
        if isinstance(expr, ast.BoolOp):
            expr.values = [mark(v) for v in expr.values]
            return expr
        key = chr(65 + index)
        index += 1
        return ast.Call(ast.Name('record', ast.Load()),
                        [ast.Constant(key), expr], [])

    def record(key, value):
        events.append(key + ('+' if value else '-'))
        return value

    def loop(items):
        for item in items:
            events.append('*+')
            yield item
        events.append('*-')

    for node in sorted(ast.walk(tree), key=lambda n: getattr(n, 'lineno', 0)):
        if isinstance(node, ast.If):
            node.test = mark(node.test)
        if isinstance(node, ast.For):
            index += 1
            node.iter = ast.Call(ast.Name('loop', ast.Load()),
                                 [node.iter], [])

    namespace = dict(function.__globals__, record=record, loop=loop)
    exec(compile(ast.fix_missing_locations(tree), '<trace>', 'exec'),
         namespace)
    return namespace[function.__name__]


def check_tree(test, function, count, concolic):
    """Run originals against the oracle and compare observed decisions."""
    root = Path(__file__).parent / 'test' / 'whitebox' / 'symbolic_execution'
    path = root / (function.__name__ + '.json')
    rows = json.loads(path.read_text(encoding='utf8'))
    test.assertEqual(len(rows), count)
    test.assertEqual(len({tuple(row[0]) for row in rows}), count)
    events = []
    traced = _traced(function, events)
    observed = []
    for number, (route, args, expected, parent, pos) in enumerate(rows, 1):
        with test.subTest(path=number):
            if (function.__name__ == 'price_alerts'
                    and isinstance(expected, list)):
                expected = [tuple(rule) for rule in expected]
            events.clear()
            for call in (function, traced):
                if isinstance(expected, str):
                    error = {'ValueError': ValueError, 'TypeError': TypeError}
                    with test.assertRaises(error[expected]):
                        call(*args)
                else:
                    test.assertEqual(call(*args), expected)
            test.assertEqual(events, route)
            if concolic and number > 1:
                test.assertTrue(0 < parent < number)
                base = observed[parent - 1]
                test.assertEqual(base[:pos], events[:pos])
                test.assertEqual(base[pos][0], events[pos][0])
                test.assertNotEqual(base[pos][1], events[pos][1])
        observed.append(events.copy())
