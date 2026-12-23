"""Second group of built-in command declarations."""

from collections import Counter, deque
from difflib import ndiff
import math
import random
import re

from . import numerics as n
from .commands import A, B, C, ID, M, words
from .model import Visual
from .registry import Parameter as P, add, boolean, choice, count, interval, number, nums, positive, reference as ref, rows


def basic(name, desc, example, *args, **options):
    add(name, B, desc, example, *args, priority=False, **options)


basic("image", "Display a project-local raster image.", 'image i "assets/grid.png"', ID, P("file"))
basic("compare", "Compare two explanations side by side.", 'compare c "Training" "Inference"',
      ID, P("left"), P("right"))
basic("timeline", "Place milestones in the order listed.", 'timeline t "Idea|Prototype|Launch"',
      ID, P("text"))
basic("focus", "Temporarily dim other visuals.", "text a Detail\ntext b Context\nfocus a", ref(), creates=False)
basic("transition", "Briefly fade the stage through the background.", "transition dur=1",
      P("style", choice("fade", "cut"), "fade"), creates=False)
basic("sfx", "Play a project-local sound effect.", 'sfx "assets/tone.wav"',
      P("file"), P("volume", positive, .7), creates=False)


def sampled(args, objects):
    return n.expression(objects[args["target"]].data["expr"])


def tangent(args, objects):
    x = args["at"]
    fn = sampled(args, objects)
    value, slope = fn(x), n.derivative(fn, x)
    lo, hi = objects[args["target"]].data["x"]
    if not lo <= x <= hi:
        raise ValueError("the tangent point must be inside the plot range")
    return Visual("tangent", {**args, "point": (x, value), "slope": slope})


def integration(kind, args, objects):
    fn = sampled(args, objects)
    a, b = args["x"]
    lo, hi = objects[args["target"]].data["x"]
    if not lo <= a < b <= hi:
        raise ValueError("the integration interval must be inside the plot range")
    count_ = args["slices"] if kind == "riemann" else 80
    width = (b - a) / count_
    rectangles = tuple((a + i * width, width, fn(a + (i + .5) * width)) for i in range(count_))
    return Visual(kind, {**args, "rectangles": rectangles,
                         "points": tuple((a + i * width, fn(a + i * width)) for i in range(count_ + 1)),
                         "area": sum(w * height for _, w, height in rectangles)})


def limits(args, _):
    fn, at = n.expression(args["expr"]), args["at"]
    samples = tuple((eps, fn(at - eps), fn(at + eps)) for eps in (.1, .01, .001, .0001))
    return Visual("limit", {**args, "values": samples})


def xy(values):
    if any(len(row) != 2 for row in values):
        raise ValueError("use pairs such as 1,2;3,4")
    return values


def grid_transform(args, _):
    transform = args["values"]
    if len(transform) != 2 or len(transform[0]) != 2:
        raise ValueError("provide a 2×2 matrix")
    lines = tuple(((i, -2), (i, 2)) for i in range(-2, 3)) + tuple(
        ((-2, i), (2, i)) for i in range(-2, 3))
    def map_pt(point):
        return tuple(sum(component * x for component, x in zip(row, point)) for row in transform)
    transformed = tuple(tuple(map_pt(pt) for pt in line) for line in lines)
    return Visual("lintransform", {**args, "before": lines, "after": transformed})


def geometry(args, _):
    points = xy(args["points"])
    mode = args["shape"]
    minimum = {"points": 1, "line": 2, "polygon": 3, "circle": 2, "angle": 3}[mode]
    if len(set(points)) < minimum:
        raise ValueError(f"{mode} requires {minimum} distinct points")
    return Visual("geometry", {**args, "points": points})


def graph_edges(args, _):
    names = words(args["nodes"])
    if len(set(names)) != len(names):
        raise ValueError("graph node names must be unique")
    edges = []
    for item in words(args["edges"]):
        left, _, right = item.partition("-")
        if left not in names or right not in names or left == right:
            raise ValueError(f"invalid edge '{item}'. Use two distinct node names such as a-b")
        edges.append((names.index(left), names.index(right)))
    return Visual("graph", {"labels": names, "edges": tuple(edges)})


def distribution(args, _):
    values, mode = args["values"], args["mode"]
    if mode == "bell":
        if len(values) != 2 or values[1] <= 0:
            raise ValueError("bell mode needs mean,standard-deviation")
        mean, sd = values
        points = n.sample(lambda x: math.exp(-((x-mean)/sd)**2 / 2) / (sd*math.sqrt(math.tau)),
                          (mean-4*sd, mean+4*sd))
        return Visual("dist", {**args, "points": points})
    lo, hi = min(values), max(values)
    if lo == hi:
        return Visual("dist", {**args, "counts": (len(values),), "labels": (lo,)})
    bins = min(args["bins"], 10)
    width = (hi - lo) / bins
    counts = [0] * bins
    for value in values:
        counts[min(bins - 1, int((value - lo) / width))] += 1
    return Visual("dist", {**args, "counts": tuple(counts),
                           "labels": tuple(f"{lo + i * width:.3g}–{lo + (i + 1)*width:.3g}" for i in range(bins))})


def probabilities(args, _):
    p, q = args["p"], args["q"]
    if not (0 <= p <= 1 and 0 <= q <= 1):
        raise ValueError("probabilities must be between 0 and 1")
    return Visual("prob_tree", {**args, "leaves": (p*q, p*(1-q), (1-p)*q, (1-p)*(1-q))})


def math_cmd(name, desc, example, *args, **options):
    add(name, M, desc, example, *args, priority=False, **options)


math_cmd("tangent", "Estimate a tangent slope by central differences.", 'plot g "x**2"\ntangent g at=1',
         ref(kind="plot"), P("at", number, 0.0), handler=tangent, creates=False)
math_cmd("area", "Shade a signed integral with its midpoint estimate.", 'plot g "x**2"\narea g 0..2',
         ref(kind="plot"), P("x", interval), handler=lambda a, o: integration("area", a, o), creates=False)
math_cmd("riemann", "Show signed midpoint rectangles and their sum.", 'plot g "x**2"\nriemann g 0..2 slices=6',
         ref(kind="plot"), P("x", interval), P("slices", count, 8),
         handler=lambda a, o: integration("riemann", a, o), creates=False)
math_cmd("limit", "Compare samples approaching a point from both sides.", 'limit l "(x**2-1)/(x-1)" at=1',
         ID, P("expr"), P("at", number, 0.0), handler=limits)
math_cmd("numberline", "Place numeric values on a number line.", "numberline n -2,0,1,3",
         ID, P("values", nums))
math_cmd("lintransform", "Deform a Cartesian grid using a linear map.", 'lintransform t "1,1;0,1"',
         ID, P("values", rows), handler=grid_transform)
math_cmd("geometry", "Draw points, a line, polygon, circle, or angle.", 'geometry g "0,0;3,0;1,2" shape=polygon',
         ID, P("points", rows), P("shape", choice("points", "line", "polygon", "circle", "angle"), "polygon"),
         handler=geometry)
math_cmd("graph", "Draw edges between named nodes.", 'graph g "a|b|c|d" "a-b|b-c|b-d"',
         ID, P("nodes"), P("edges"), handler=graph_edges)
math_cmd("dist", "Show a histogram or normal density.", "dist h 1,1,2,3,5,5,5",
         ID, P("values", nums), P("mode", choice("hist", "bell"), "hist"), P("bins", count, 5),
         handler=distribution)
math_cmd("prob_tree", "Compute the branches of two independent Bernoulli trials.", "prob_tree p 0.6 0.25",
         ID, P("p", number), P("q", number), handler=probabilities)


def collection(kind, args, _):
    if not args["ops"]:
        return Visual(kind, args)
    values = deque(args["values"])
    frames = [(tuple(values), "Initial state")]
    for token in words(args["ops"]):
        action, _, raw = token.partition(":")
        if (kind, action) in (("stack", "push"), ("queue", "enqueue")) and raw:
            value = number(raw)
            values.append(value)
            status = f"{action} {value:g}"
        elif (kind, action) in (("stack", "pop"), ("queue", "dequeue")) and values and not raw:
            value = values.pop() if kind == "stack" else values.popleft()
            status = f"{action} {value:g}"
        else:
            raise ValueError(f"cannot apply '{token}' to this {kind}")
        if len(values) > 16:
            raise ValueError("use at most 16 collection items")
        frames.append((tuple(values), status))
    return Visual(kind, {**args, "frames": tuple(frames)})


def hashmap(args, _):
    keys = words(args["keys"])
    if len(set(keys)) != len(keys):
        raise ValueError("use unique keys")
    size = min(args["buckets"], 12)
    slots = [[] for _ in range(size)]
    for key in keys:
        slots[sum(key.encode()) % size].append(key)
    return Visual("hashmap", {"values": tuple((i, " → ".join(bucket) or "—")
                                              for i, bucket in enumerate(slots))})


def factorial(args, _):
    size = args["n"]
    if size > 12:
        raise ValueError("use n from 1 to 12")
    frames = tuple(f"{i}! = {i} × ({i-1}!)" for i in range(size, 0, -1))
    frames += ("0! = 1",) + tuple(f"{i}! = {math.factorial(i)}" for i in range(1, size + 1))
    return Visual("recursion", {**args, "frames": frames})


def bigo(args, _):
    points = tuple(range(1, args["n"] + 1))
    return Visual("bigo", {"points": tuple((x, 1) for x in points),
                           "series": tuple(tuple((x, f(x)) for x in points)
                                           for f in (math.log2, float, lambda x: x*x))})


def code_cmd(name, desc, example, *args, **options):
    add(name, C, desc, example, *args, priority=False, **options)


code_cmd("diff", "Show a line-by-line diff between two snippets.", 'diff d "x = 1" "x = 2"',
         ID, P("before"), P("after"), handler=lambda a, _: Visual("diff",
         {"lines": tuple(line for line in ndiff(a["before"].splitlines(), a["after"].splitlines())
                         if not line.startswith("?"))}))
code_cmd("vars", "Watch named values change across supplied frames.", 'vars v "count=0,total=0|count=1,total=3"',
         ID, P("text"), handler=lambda a, _: Visual("vars", {"frames": words(a["text"])}))
code_cmd("stack", "Show LIFO storage with optional push and pop operations.", 'stack s 1,2 ops="push:3|pop"',
         ID, P("values", nums), P("ops", str, ""), handler=lambda a, o: collection("stack", a, o))
code_cmd("queue", "Show FIFO storage with optional enqueue and dequeue operations.", 'queue q 1,2 ops="enqueue:3|dequeue"',
         ID, P("values", nums), P("ops", str, ""), handler=lambda a, o: collection("queue", a, o))
code_cmd("linkedlist", "Draw nodes in traversal order.", 'linkedlist l "head|A|B|null"', ID, P("text"))
code_cmd("hashmap", "Place keys in toy checksum buckets and show collisions.", 'hashmap h "ant|cat|dog" buckets=4',
         ID, P("keys"), P("buckets", count, 4), handler=hashmap)
code_cmd("sort", "Run insertion sort and show each insertion.", "sort s 8,2,4,1", ID, P("values", nums),
         handler=lambda a, _: Visual("sort", {**a, "frames": n.insertion_sort(a["values"])}))
code_cmd("recursion", "Trace factorial calls and return values.", "recursion r 4", ID, P("n", count),
         handler=factorial)
code_cmd("bigo", "Compare constant, logarithmic, linear and quadratic growth.", "bigo b n=16",
         ID, P("n", count, 16), handler=bigo)


def gradients(args, objects):
    net = objects[args["target"]].data
    if len(args["inputs"]) != net["sizes"][0]:
        raise ValueError("inputs must match the first layer size")
    values = n.forward(net["weights"], args["inputs"])
    loss, matrices = n.backprop(net["weights"], values, args["expected"])
    return Visual("backprop", {**args, "loss": loss, "frames": tuple(reversed(matrices))})


def loss_curve(args, _):
    if any(value < 0 for value in args["values"]):
        raise ValueError("use nonnegative loss values")
    return Visual("losscurve", {"points": tuple(enumerate(args["values"]))})


def temperature(args, _):
    if any(temp <= 0 for temp in args["temps"]):
        raise ValueError("use positive temperatures")
    values = tuple(n.softmax(args["logits"], temp) for temp in args["temps"])
    if len(values) > 8:
        raise ValueError("use at most eight temperatures")
    return Visual("temperature", {**args, "frames": tuple(zip(args["temps"], values))})


def decision(args, _):
    if len(args["weights"]) != 3:
        raise ValueError("use three coefficients for ax + by + c")
    a, b, c = args["weights"]
    if a == b == 0:
        raise ValueError("the boundary needs a nonzero x or y coefficient")
    points = xy(args["points"])
    groups = tuple(int(a*x + b*y + c >= 0) for x, y in points)
    return Visual("decision_boundary", {**args, "points": points, "groups": groups})


def embedding(args, _):
    points = xy(args["points"])
    if len(words(args["text"])) != len(points):
        raise ValueError("give each point a label")
    return Visual("embed", {**args, "points": points})


def clusters(args, _):
    points = xy(args["points"])
    frames = n.cluster(points, args["k"])
    return Visual("kmeans", {**args, "points": points, "frames": frames})


def overfitting(args, _):
    rng = random.Random(args["seed"])
    truth = math.sin
    train = tuple((i * math.pi / 5, truth(i * math.pi / 5) + rng.gauss(0, .22)) for i in range(6))
    def interpolate(x):
        return sum(y * math.prod((x - xx) / (px - xx) for xx, _ in train if xx != px) for px, y in train)
    points = n.sample(truth, (0, math.pi))
    fancy = n.sample(interpolate, (0, math.pi))
    return Visual("overfit", {"points": points, "series": (fancy,), "sample": train})


def confusion(args, _):
    if len(args["truth"]) != len(args["pred"]):
        raise ValueError("truth and pred must have the same length")
    labels = tuple(sorted(set(args["truth"] + args["pred"])))
    if len(labels) > 10:
        raise ValueError("use at most ten classes")
    pairs = Counter(zip(args["truth"], args["pred"]))
    values = tuple(tuple(pairs[t, p] for p in labels) for t in labels)
    accuracy = sum(pairs[label, label] for label in labels) / len(args["truth"])
    return Visual("confusion", {"values": values, "labels": labels, "accuracy": accuracy})


def diffuse(args, _):
    if len(args["values"]) > 8 or len(args["values"][0]) > 8:
        raise ValueError("use a grid at most 8×8")
    rng = random.Random(args["seed"])
    clean = args["values"]
    noise = tuple(tuple(rng.gauss(0, 1) for _ in row) for row in clean)
    frames = []
    for i in range(args["steps"] + 1):
        alpha = 1 - i / args["steps"]
        frame = tuple(tuple(math.sqrt(alpha)*x + math.sqrt(1-alpha)*z for x, z in zip(row, other))
                      for row, other in zip(clean, noise))
        frames.append((alpha, frame))
    return Visual("diffusion", {"frames": tuple(frames)})


def retrieval(args, _):
    tokenize = lambda text: set(re.findall(r"\w+", text.lower()))
    query = tokenize(args["query"])
    chunks = words(args["passages"])
    if not query:
        raise ValueError("the query needs at least one word")
    def score(text):
        tokens = tokenize(text)
        return len(tokens & query) / math.sqrt(len(query) * len(tokens)) if tokens else 0
    ranked = sorted(((chunk, score(chunk)) for chunk in chunks), key=lambda pair: -pair[1])
    return Visual("rag", {**args, "ranked": tuple(ranked[:3])})


def gridworld(args, _):
    lines = words(args["grid"])
    if len({len(row) for row in lines}) != 1 or len(lines) > 10 or len(lines[0]) > 10:
        raise ValueError("use equal grid rows of at most 10×10")
    cells = {(x, y): symbol for y, row in enumerate(lines) for x, symbol in enumerate(row)}
    starts = [pos for pos, symbol in cells.items() if symbol == "S"]
    goals = [pos for pos, symbol in cells.items() if symbol == "G"]
    if len(starts) != 1 or len(goals) != 1 or set(cells.values()) - set("SG.#"):
        raise ValueError("use one S, one G, dots for open cells and # for walls")
    queue = deque([(starts[0],)])
    seen = {starts[0]}
    path = ()
    while queue:
        route = queue.popleft()
        x, y = route[-1]
        if (x, y) == goals[0]:
            path = route
            break
        for pos in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
            if pos not in seen and cells.get(pos) in ("G", "."):
                seen.add(pos)
                queue.append((*route, pos))
    return Visual("gridworld", {"rows": lines, "frames": tuple(path[:i+1] for i in range(len(path)))})


def ai_cmd(name, desc, example, *args, **options):
    add(name, A, desc, example, *args, priority=False, **options)


ai_cmd("backprop", "Compute squared-error gradients in reverse layer order.",
       "neuralnet n 2,3,1\nbackprop n 0.5,1 1", ref(kind="neuralnet"),
       P("inputs", nums), P("expected", nums), handler=gradients, creates=False)
ai_cmd("losscurve", "Plot measured loss values in order.", "losscurve l 4,2,1,0.6,0.4",
       ID, P("values", nums), handler=loss_curve)
ai_cmd("embed", "Draw labelled points from supplied two-dimensional embeddings.",
       'embed e "tea|coffee|car" "0,0;1,0.3;3,2" illustrative=true',
       ID, P("text"), P("points", rows), P("illustrative", boolean, False), handler=embedding)
ai_cmd("temperature", "Compare softmax across temperatures.", "temperature t 3,2,0 temps=0.5,1,2",
       ID, P("logits", nums), P("temps", nums, (.5, 1, 2)), handler=temperature)
ai_cmd("transformer", "Diagram a transformer block.", "transformer t", ID)
ai_cmd("convolve", "Apply a sliding kernel with valid padding and unit stride.",
       'convolve c "1,2,3;4,5,6;7,8,9" "1,0;0,-1"', ID, P("grid", rows), P("kernel", rows),
       handler=lambda a, _: Visual("convolve", {**a, "values": n.convolution(a["grid"], a["kernel"])}))
ai_cmd("decision_boundary", "Classify points by the sign of a linear score.",
       'decision_boundary d "0,0;2,1;1,3;-1,-1" 1,1,-2 illustrative=true', ID, P("points", rows),
       P("weights", nums), P("illustrative", boolean, False), handler=decision)
ai_cmd("kmeans", "Run Lloyd's algorithm and show changing clusters.",
       'kmeans k "0,0;1,1;3,3;4,4" k=2 illustrative=true', ID, P("points", rows),
       P("k", count, 2), P("illustrative", boolean, False), handler=clusters)
ai_cmd("overfit", "Compare a noisy interpolant with its synthetic data-generating curve.",
       "overfit o", ID, P("seed", count, 7), handler=overfitting)
ai_cmd("confusion", "Count true versus predicted labels and compute accuracy.",
       "confusion c 0,1,1,0 0,1,0,0", ID, P("truth", nums), P("pred", nums), handler=confusion)
ai_cmd("diffusion", "Show the forward diffusion formula on a small grid with seeded Gaussian noise.",
       'diffusion d "0,0,0;0,1,0;0,0,0" steps=4', ID, P("values", rows),
       P("steps", count, 4), P("seed", count, 3), handler=diffuse)
ai_cmd("rag", "Rank passages with token-overlap cosine and show retrieval feeding a prompt.",
       'rag r "planet rings" "Saturn has rings|Mars is rocky|A planet orbits a star"',
       ID, P("query"), P("passages"), handler=retrieval)
ai_cmd("agent_loop", "Diagram a conceptual observe, decide, act, and check loop.", "agent_loop a", ID)
ai_cmd("gridworld", "Find a shortest four-neighbour route through a grid.",
       'gridworld g "S.#.|..#.|...G"', ID, P("grid"), handler=gridworld)
