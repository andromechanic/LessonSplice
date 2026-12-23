"""Built-in command registry and portable command handlers."""

import math
import re

from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

from . import numerics as n
from .model import Visual
from .registry import (
    Parameter as P, add, boolean, choice, count, identifier, interval, number,
    nums, positive, reference as ref, rows, wording,
)

ID = P("id", identifier)
TITLE = P("title")

add("video", "Script", "Set the title and video options.", 'video "A short lesson"', TITLE,
    P("size", choice("16:9", "9:16", "1:1"), "16:9"),
    P("theme", choice("chalk", "paper", "neon"), "chalk"),
    P("math", choice("typst", "latex"), "typst"),
    P("captions", boolean, True), P("music", str, ""),
    P("narration", choice("off", "auto"), "off"), creates=False)
add("cast", "Script", "Declare actors used in the video.", "cast pip nova",
    P("characters"), creates=False)
add("scene", "Script", "Start a scene and optionally retain objects.", "scene intro",
    P("name", identifier), P("keep", str, ""), creates=False)
add("voice", "Script", "Assign an installed voice to a character.", 'voice pip "Voice name"',
    P("character", identifier), P("voice"), creates=False)
add("say", "Script", "Speak or narrate a caption.", "pip [curious]: What happens next?",
    P("text"), P("actor", str, ""), P("mood", str, "neutral"), P("audio", str, ""), creates=False)
add("action", "Script", "Animate a character.", "pip.point diagram",
    P("actor", identifier), P("action", identifier), P("target", str, ""), creates=False)

B = "Basics"
add("title", B, "Give a scene its own large heading.", 'title t "A smaller question"', ID, P("text"))
add("text", B, "Show a short piece of text.", 'text t "One idea at a time."', ID, P("text"))
add("bullets", B, "List items separated by | or line breaks.", 'bullets b "Read|Run|Review"', ID, P("text"))
add("callout", B, "Emphasize a takeaway, tip, or warning.", 'callout c "Check the boundary" tone=warning',
    ID, P("text"), P("tone", choice("note", "tip", "warning"), "note"))
add("arrow", B, "Draw an arrow between two labels.", 'arrow a "Input" "Output"', ID, P("start"), P("end"))
add("box", B, "Put a border around a label.", 'box b "Hidden state"', ID, P("text"))
add("table", B, "Show rows separated by ; and columns by |.", 'table t "Name|Value;A|12;B|8"',
    ID, P("text"))
add("flowchart", B, "Connect stages in the order given.", 'flowchart f "Read|Compute|Display"',
    ID, P("text"))
add("highlight", B, "Draw a temporary outline around an object.", "text a Look\nhighlight a",
    ref(), creates=False)
add("morph", B, "Transform the source into an existing destination ID.", "text a Start\ntext b Finish\nmorph a b",
    ref("source"), ref(), creates=False)
add("zoom", B, "Briefly enlarge the object inside its zone.", "text a Detail\nzoom a",
    ref(), creates=False)
add("clear", B, "Remove an object, or clear every visual.", "text a Temporary\nclear a",
    P("target", default="all"), creates=False)
add("wait", B, "Pause for the given number of seconds.", "wait 1", P("seconds", positive),
    creates=False)


def plot(args, _):
    fn = n.expression(args["expr"])
    return Visual("plot", {**args, "points": n.sample(fn, args["x"])})


def matrix_product(args, objects):
    a, b = (objects[args[key]].data["values"] for key in ("a", "b"))
    return Visual("matmul", {**args, "values": n.product(a, b)})


M = "Math"
add("eq", M, "Typeset a math expression without delimiters.", 'eq e "frac(a, b)"',
    ID, P("text"))
add("step", M, "Reveal a derivation one equation per line.", "step s <<<\n2(x+1) = 6\nx = 2\n>>>",
    ID, P("text"))
add("plot", M, "Plot a restricted arithmetic expression in x.", 'plot g "(x-3)**2" x=-1..7',
    ID, P("expr"), P("x", interval, (-5, 5)), P("xlabel", wording, "x"), P("ylabel", wording, "y"),
    handler=plot)
add("vector", M, "Draw a vector from the origin.", "vector v 3,2", ID, P("values", nums))
add("matrix", M, "Show a matrix from comma-separated cells and semicolon-separated rows.",
    'matrix a "1,2;3,4"', ID, P("values", rows))
add("matmul", M, "Multiply two existing matrices.", 'matrix a "1,2;3,4"\nmatrix b "2,0;0,2"\nmatmul c a b',
    ID, ref("a", "matrix|matmul"), ref("b", "matrix|matmul"), handler=matrix_product)


def language(value):
    try:
        get_lexer_by_name(value)
    except ClassNotFound:
        raise ValueError("use a Pygments language alias such as python, js or text") from None
    return value


def code_panel(args, _):
    if len(args["text"].splitlines()) > 18 or max(map(len, args["text"].splitlines())) > 90:
        raise ValueError("code cannot fit. Use at most 18 lines of 90 characters")
    return Visual("code", args)


def code_walk(args, objects):
    code = objects[args["target"]].data
    last = len(code["text"].splitlines())
    lines = nums(args["lines"]) if args["lines"] else tuple(range(1, last + 1))
    if any(line != int(line) or not 1 <= line <= last for line in lines):
        raise ValueError(f"line numbers must be integers from 1 to {last}")
    return Visual("run", {**args, "frames": tuple(map(int, lines))})


def binary(args, _):
    values, target = args["values"], args["target"]
    index, steps = n.binary_search(values, target)
    return Visual("bsearch", {**args, "index": index, "frames": steps})


def tree(args, _):
    labels = words(args["text"])
    return Visual("tree", {"labels": labels, "edges": tuple(((i - 1)//2, i) for i in range(1, len(labels)))})


def words(value):
    labels = tuple(piece.strip() for piece in re.split(r"[|\n]", value) if piece.strip())
    if not 1 <= len(labels) <= 16:
        raise ValueError("use 1 to 16 items separated by | or line breaks")
    return labels


C = "Code"
add("code", C, "Show syntax-highlighted source code.", "code c lang=python <<<\nx = 3\nprint(x)\n>>>",
    ID, P("text"), P("lang", language, "python"), handler=code_panel)
add("run", C, "Highlight code lines in order using a comma-separated line list.",
    "code c lang=python <<<\nx = 3\nprint(x)\n>>>\nrun c lines=1,2", ref(kind="code"),
    P("lines", str, ""), handler=code_walk, creates=False)
add("terminal", C, "Show a transcript in a terminal panel.", "terminal t <<<\n$ python demo.py\n42\n>>>",
    ID, P("text"))
add("array", C, "Show values in indexed cells.", "array a 2,4,8,16", ID, P("values", nums))
add("tree", C, "Show a complete binary tree in level order.", 'tree t "root|left|right|leaf"',
    ID, P("text"), handler=tree)
add("bsearch", C, "Run binary search on sorted values.", "bsearch b 1,3,5,7,9 7",
    ID, P("values", nums), P("target", number), handler=binary)


def network(args, _):
    sizes = args["sizes"]
    if not 2 <= len(sizes) <= 6 or any(x != int(x) or not 1 <= x <= 8 for x in sizes):
        raise ValueError("use 2 to 6 layers with 1 to 8 nodes each")
    sizes = tuple(map(int, sizes))
    return Visual("neuralnet", {"sizes": sizes, "weights": n.weights(sizes)})


def network_forward(args, objects):
    net = objects[args["target"]].data
    values = args["inputs"]
    if len(values) != net["sizes"][0]:
        raise ValueError("inputs must match the first layer size")
    outputs = n.forward(net["weights"], values)
    return Visual("forward", {**args, "frames": outputs})


def descend(args, objects):
    plot_data = objects[args["target"]].data
    fn = n.expression(plot_data["expr"])
    points = n.descent(fn, args["start"], args["lr"], args["steps"])
    if any(not plot_data["x"][0] <= x <= plot_data["x"][1] for x, _ in points):
        raise ValueError("a descent step is outside the plot. Widen x or lower lr")
    return Visual("descend", {**args, "frames": points})


def tokenize(args, _):
    chunks = tuple(re.findall(r"\w+|[^\w\s]", args["text"]))
    if not 1 <= len(chunks) <= 18:
        raise ValueError("use 1 to 18 words or punctuation tokens")
    return Visual("tokens", {**args, "labels": chunks})


def attend(args, _):
    tokens = words(args["text"])
    if len(tokens) > 8:
        raise ValueError("use at most eight attention tokens")
    generated = not args["queries"] and not args["keys"]
    if generated:
        vectors = tuple((math.sin(i + 1), math.cos(i + 1), math.sin((i + 1) * 2)) for i in range(len(tokens)))
        queries = keys = vectors
    else:
        if not args["queries"] or not args["keys"]:
            raise ValueError("supply both queries and keys")
        queries, keys = rows(args["queries"]), rows(args["keys"])
    if len(queries) != len(tokens) or len(keys) != len(tokens):
        raise ValueError("provide one query and key row per token")
    return Visual("attend", {"labels": tokens, "values": n.attention(queries, keys),
                             "illustrative": generated or args["illustrative"]})


def probability(args, _):
    return Visual("softmax", {**args, "probabilities": n.softmax(args["logits"], args["temp"])})


A = "AI"
add("neuralnet", A, "Draw a dense network with illustrative weights.", "neuralnet n 2,3,1",
    ID, P("sizes", nums), handler=network)
add("forward", A, "Compute sigmoid activations layer by layer.",
    "neuralnet n 2,3,1\nforward n 1,0.5", ref(kind="neuralnet"), P("inputs", nums),
    handler=network_forward, creates=False)
add("descend", A, "Take gradient descent steps on an existing plot.",
    'plot g "(x-3)**2" x=-1..7\ndescend g start=-0.5 lr=0.2 steps=10', ref(kind="plot"),
    P("start", number, 0.0), P("lr", positive, .2), P("steps", count, 8),
    handler=descend, creates=False)
add("tokens", A, "Show illustrative word and punctuation tokenisation.",
    'tokens t "Models read tokens."', ID, P("text"), handler=tokenize)
add("attend", A, "Compute scaled dot-product attention from token vectors.",
    'attend a "we|read|books"', ID, P("text"), P("queries", str, ""), P("keys", str, ""),
    P("illustrative", boolean, False), handler=attend)
add("softmax", A, "Convert logits to probabilities.", "softmax s 2,1,0",
    ID, P("logits", nums), P("temp", positive, 1.0), handler=probability)

# Import after category and shared helper declarations.
from . import extra_commands as _extra_commands
