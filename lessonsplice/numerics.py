"""Bounded expression evaluation and deterministic teaching algorithms."""

import ast
import math
import operator

FUNCTIONS = {name: getattr(math, name) for name in ("sin", "cos", "tan", "exp", "sqrt", "log", "log2")}
FUNCTIONS["abs"] = abs
CONSTANTS = {"pi": math.pi, "e": math.e}
BINARY = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
          ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod}
UNARY = {ast.USub: operator.neg, ast.UAdd: operator.pos}


def expression(source):
    if len(source) > 250:
        raise ValueError("use a shorter expression in x")
    try:
        tree = ast.parse(source, mode="eval")
    except SyntaxError:
        raise ValueError("invalid expression. Use x, numbers and operators such as **") from None
    if len(list(ast.walk(tree))) > 120:
        raise ValueError("use a simpler expression")

    def compile_node(node):
        match node:
            case ast.Constant(value=value) if type(value) in (int, float) and abs(value) <= 1e12:
                return lambda x: float(value)
            case ast.Name(id="x"):
                return lambda x: x
            case ast.Name(id=name) if name in CONSTANTS:
                return lambda x: CONSTANTS[name]
            case ast.BinOp(left=left, op=op, right=right) if type(op) in BINARY:
                a, b = compile_node(left), compile_node(right)
                def calculate(x):
                    y = b(x)
                    if isinstance(op, ast.Pow) and abs(y) > 24:
                        raise ValueError("exponent must stay within -24..24")
                    return bounded(BINARY[type(op)](a(x), y))
                return calculate
            case ast.UnaryOp(op=op, operand=operand) if type(op) in UNARY:
                evaluate = compile_node(operand)
                return lambda x: UNARY[type(op)](evaluate(x))
            case ast.Call(func=ast.Name(id=name), args=[arg], keywords=[]) if name in FUNCTIONS:
                evaluate = compile_node(arg)
                return lambda x: bounded(FUNCTIONS[name](evaluate(x)))
            case _:
                raise ValueError("use arithmetic in x and approved functions such as sin(x) or sqrt(x)")

    return compile_node(tree.body)


def bounded(value):
    if isinstance(value, complex) or not math.isfinite(value) or abs(value) > 1e50:
        raise ValueError("expression is outside the real plotting range")
    return value


def sample(function, domain, count=101):
    lo, hi = domain
    points = []
    for i in range(count):
        x = lo + (hi - lo) * i / (count - 1)
        try:
            y = function(x)
        except (ArithmeticError, ValueError):
            y = None
        points.append((x, y))
    if sum(y is not None for _, y in points) < 2:
        raise ValueError("the expression has no plottable values in this range")
    return tuple(points)


def derivative(function, x):
    dx = max(1e-5, abs(x) * 1e-6)
    return bounded((function(x + dx) - function(x - dx)) / (2 * dx))


def descent(function, start, rate, steps):
    points = [(start, function(start))]
    for _ in range(steps):
        x, _ = points[-1]
        new_x = bounded(x - rate * derivative(function, x))
        points.append((new_x, function(new_x)))
    return tuple(points)


def product(a, b):
    if len(a[0]) != len(b):
        raise ValueError("the first matrix must have as many columns as the second has rows")
    return tuple(tuple(sum(x * y for x, y in zip(row, column)) for column in zip(*b)) for row in a)


def softmax(values, temperature=1):
    top = max(values)
    weights = [math.exp((x - top) / temperature) for x in values]
    normalizer = sum(weights)
    return tuple(weight / normalizer for weight in weights)


def binary_search(values, target):
    if tuple(values) != tuple(sorted(values)):
        raise ValueError("binary search needs ascending values. Sort the input first")
    steps = []
    low, high = 0, len(values) - 1
    while low <= high:
        mid = (low + high) // 2
        value = values[mid]
        result = "found" if value == target else "right" if value < target else "left"
        steps.append((low, mid, high, result))
        if result == "found":
            return mid, tuple(steps)
        if result == "right":
            low = mid + 1
        else:
            high = mid - 1
    return None, tuple(steps)


def insertion_sort(values):
    array = list(values)
    frames = [(tuple(array), 0)]
    for i in range(1, len(array)):
        value = array[i]
        j = i
        while j and array[j - 1] > value:
            array[j] = array[j - 1]
            j -= 1
        array[j] = value
        frames.append((tuple(array), j))
    return tuple(frames)


def sigmoid(value):
    weight = math.exp(-abs(value))
    return 1 / (1 + weight) if value >= 0 else weight / (1 + weight)


def weights(sizes):
    return tuple(tuple(tuple(math.sin(1 + 7 * layer + i + j * 3) for i in range(n))
                       for j in range(m)) for layer, (n, m) in enumerate(zip(sizes, sizes[1:])))


def forward(weights_by_layer, inputs):
    outputs = [tuple(inputs)]
    for layer in weights_by_layer:
        outputs.append(tuple(sigmoid(sum(a*b for a, b in zip(node, outputs[-1]))) for node in layer))
    return tuple(outputs)


def backprop(weights_by_layer, activations, target):
    output = activations[-1]
    if len(output) != len(target):
        raise ValueError("target length must equal the network output size")
    delta = tuple((out - expected) * out * (1 - out) for out, expected in zip(output, target))
    layers = []
    for i in reversed(range(len(weights_by_layer))):
        matrix = weights_by_layer[i]
        layers.append(tuple(tuple(d * value for value in activations[i]) for d in delta))
        delta = tuple(value * (1 - value) * sum(d * w for d, w in zip(delta, weights_column))
                      for value, weights_column in zip(activations[i], zip(*matrix)))
    loss = sum((out - expected) ** 2 / 2 for out, expected in zip(output, target))
    return loss, tuple(reversed(layers))


def attention(queries, keys):
    if len(queries[0]) != len(keys[0]):
        raise ValueError("query and key widths must match")
    scale = math.sqrt(len(keys[0]))
    return tuple(softmax([sum(a*b for a, b in zip(query, key)) / scale for key in keys])
                 for query in queries)


def convolution(grid, kernel):
    height, width = len(kernel), len(kernel[0])
    if height > len(grid) or width > len(grid[0]):
        raise ValueError("kernel must fit inside the input")
    return tuple(tuple(sum(grid[r+i][c+j] * kernel[i][j] for i in range(height) for j in range(width))
                       for c in range(len(grid[0]) - width + 1)) for r in range(len(grid) - height + 1))


def cluster(points, k, iterations=6):
    if k > len(set(points)):
        raise ValueError("k cannot exceed the number of distinct points")
    centers = tuple(dict.fromkeys(points))[:k]
    frames = []
    for _ in range(iterations):
        labels = tuple(min(range(k), key=lambda i: math.dist(point, centers[i])) for point in points)
        frames.append((centers, labels))
        groups = [[p for p, label in zip(points, labels) if label == i] for i in range(k)]
        new = tuple(tuple(sum(axis)/len(group) for axis in zip(*group)) if group else centers[i]
                    for i, group in enumerate(groups))
        if new == centers:
            break
        centers = new
    if centers != frames[-1][0]:
        labels = tuple(min(range(k), key=lambda i: math.dist(point, centers[i])) for point in points)
        frames.append((centers, labels))
    return tuple(frames)
