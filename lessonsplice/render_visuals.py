"""Manim view functions for portable visual data."""

import math
from textwrap import fill

import numpy as np
from manim import (
    Arrow, Axes, Circle, Code, Dot, FadeIn, FadeOut,
    ImageMobject, Indicate, LaggedStart, Line, MathTex, MathTypst,
    Polygon, Rectangle, ReplacementTransform, RoundedRectangle, Succession,
    SurroundingRectangle, Text, Transform, UpdateFromAlphaFunc, VGroup, VMobject, Wait, DOWN, RIGHT,
    UP, LEFT, linear,
)


def label(value, theme, size=33, *, color=None, bold=False, mono=False, wrap=0):
    text = str(value)
    if wrap:
        text = "\n".join(fill(line, wrap) for line in text.splitlines())
    return Text(text or " ", font="monospace" if mono else "sans-serif",
                font_size=size, color=color or theme.text, weight="BOLD" if bold else "NORMAL")


def card(content, theme, border=False):
    background = RoundedRectangle(width=max(.35, content.width + .48),
                                  height=max(.35, content.height + .38), corner_radius=.14,
                                  stroke_color=theme.accent, stroke_width=1.6 if border else 0,
                                  fill_color=theme.panel, fill_opacity=1).move_to(content)
    return VGroup(background, content)


def fmt(value):
    if isinstance(value, (float, int)):
        return f"{value:.4g}"
    return str(value)


def matrix(values, theme, row_names=(), col_names=(), heat=False):
    if col_names:
        values = (tuple(col_names), *values)
    if row_names:
        names = ("", *row_names) if col_names else row_names
        values = tuple((name, *row) for name, row in zip(names, values))
    width = min(1.6, max(.64, .12 * max(len(fmt(v)) for row in values for v in row) + .25))
    height = .49
    grid = VGroup()
    for r, row in enumerate(values):
        for c, value in enumerate(row):
            opacity = .1 + .75 * max(0, min(1, float(value))) if heat and isinstance(value, (int, float)) else 1
            color = theme.accent if heat and isinstance(value, (int, float)) else theme.panel
            cell = Rectangle(width=width, height=height, fill_color=color, fill_opacity=opacity,
                             stroke_color=theme.background, stroke_width=1.3)
            foreground = theme.background if heat and opacity > .62 and color == theme.accent else theme.text
            text = label(fmt(value), theme, 22, color=foreground)
            if text.width > width - .13:
                text.scale_to_fit_width(width - .13)
            grid.add(VGroup(cell, text).move_to((c * width, -r * height, 0)))
    return grid.center()


def flow(labels, theme, cycle=False):
    groups = [card(label(item, theme, 26, wrap=17), theme, True) for item in labels]
    columns = min(4, len(groups))
    spots = VGroup(*groups).arrange_in_grid(cols=columns, buff=(.37, .64))
    arrows = VGroup()
    for index, (a, b) in enumerate(zip(groups, groups[1:])):
        if (index + 1) % columns == 0:
            continue
        arrows.add(Arrow(a.get_right(), b.get_left(), buff=.04, color=theme.accent,
                         stroke_width=2.6, max_tip_length_to_length_ratio=.36))
    if len(groups) > columns:
        for index in range(columns, len(groups), columns):
            a, b = groups[index - 1], groups[index]
            bottom, top = a.get_bottom(), b.get_top()
            y = (bottom[1] + top[1]) / 2
            ctrl = (bottom[0], y, 0), (top[0], y, 0)
            arrows.add(Line(bottom, ctrl[0], color=theme.accent, stroke_width=2),
                       Line(*ctrl, color=theme.accent, stroke_width=2),
                       Arrow(ctrl[1], top, buff=.025, color=theme.accent,
                             stroke_width=2, max_tip_length_to_length_ratio=.4))
    if cycle and len(groups) > 1:
        first, last = groups[0], groups[-1]
        start, end = last.get_bottom(), first.get_bottom()
        y = min(start[1], end[1]) - .38
        lower_start, lower_end = (start[0], y, 0), (end[0], y, 0)
        arrows.add(Line(start, lower_start, color=theme.alt, stroke_width=2),
                   Line(lower_start, lower_end, color=theme.alt, stroke_width=2),
                   Arrow(lower_end, end, buff=.025, color=theme.alt,
                         stroke_width=2, max_tip_length_to_length_ratio=.4))
    return VGroup(spots, arrows)


def graph(labels, edges, theme, positions=None):
    if positions is None:
        positions = [(1.9 * math.sin(i * math.tau / len(labels)),
                      1.45 * math.cos(i * math.tau / len(labels)), 0)
                     for i in range(len(labels))]
    nodes = VGroup()
    for name, position in zip(labels, positions):
        dot = Circle(radius=.32, stroke_color=theme.accent, stroke_width=2,
                     fill_color=theme.panel, fill_opacity=1)
        text = label(name, theme, 22, bold=True)
        if text.width > .52:
            text.scale_to_fit_width(.52)
        nodes.add(VGroup(dot, text).move_to(position))
    links = VGroup(*(Line(nodes[a].get_center(), nodes[b].get_center(), color=theme.muted,
                          stroke_width=2.0) for a, b in edges))
    result = VGroup(links, nodes)
    result.nodes = nodes
    return result


def network(sizes, theme):
    layers = []
    for i, size in enumerate(sizes):
        layer = VGroup()
        for j in range(size):
            x, y = i * 1.65, (j - (size - 1) / 2) * .59
            layer.add(Circle(radius=.205, color=theme.accent, stroke_width=2,
                             fill_color=theme.panel, fill_opacity=1).move_to((x, y, 0)))
        layers.append(layer)
    links = VGroup(*(Line(a.get_center(), b.get_center(), color=theme.muted, stroke_opacity=.55,
                          stroke_width=1.25) for left, right in zip(layers, layers[1:])
                    for a in left for b in right))
    nodes = VGroup(*layers)
    structure = VGroup(links, nodes)
    structure.center()
    result = VGroup(structure, label("Illustrative weights", theme, 19, color=theme.muted)
                    .next_to(structure, DOWN, buff=.22))
    result.layers = nodes
    return result


def curve(points, axes, color, gap=math.inf):
    strokes, path = VGroup(), []

    def finish():
        if len(path) > 1:
            strokes.add(VMobject(stroke_color=color, stroke_width=3.1).set_points_as_corners(path))
        path.clear()

    previous = None
    for x, y in points:
        if y is None:
            finish()
        else:
            if previous is not None and abs(previous - y) > gap:
                finish()
            path.append(axes.c2p(x, y))
        previous = y
    finish()
    return strokes


def plot(points, theme, xlabel="x", ylabel="y", series=(), discontinuity=False):
    all_points = tuple(points) + tuple(point for line_points in series for point in line_points)
    xs = [x for x, y in all_points if y is not None]
    ys = [y for x, y in all_points if y is not None]
    lo, hi = min(xs), max(xs)
    bottom, top = min(ys), max(ys)
    xpad = max(.2, (hi - lo) * .08)
    ypad = max(.2, (top - bottom) * .12)
    axes = Axes(x_range=[lo - xpad, hi + xpad, max(.001, (hi - lo + 2*xpad)/5)],
                y_range=[bottom - ypad, top + ypad, max(.001, (top - bottom + 2*ypad)/5)],
                x_length=5.65, y_length=2.8,
                axis_config={"color": theme.muted, "include_ticks": False, "include_tip": False})
    gap = (top - bottom + ypad) * .45 if discontinuity else math.inf
    traces = VGroup(curve(points, axes, theme.accent, gap))
    for line_points, color in zip(series, (theme.alt, theme.warn, theme.muted)):
        traces.add(curve(line_points, axes, color))
    marks = VGroup()
    for x in sorted({lo, (lo + hi) / 2, hi}):
        marks.add(label(fmt(x), theme, 16, color=theme.muted)
                  .next_to(axes.c2p(x, bottom - ypad), DOWN, buff=.09))
    for y in sorted({bottom, (bottom + top) / 2, top}):
        marks.add(label(fmt(y), theme, 16, color=theme.muted)
                  .next_to(axes.c2p(lo - xpad, y), LEFT, buff=.09))
    labels = VGroup(label(xlabel, theme, 19, color=theme.muted).next_to(axes, RIGHT, buff=.14),
                    label(ylabel, theme, 19, color=theme.muted).next_to(axes, UP, buff=.12))
    result = VGroup(axes, traces, marks, labels)
    result.axes = axes
    if discontinuity:
        result.readout = Rectangle(width=axes.width, height=.30, stroke_width=0, fill_opacity=0)
        result.readout.next_to(marks, DOWN, buff=.09)
        result.add(result.readout)
    return result


def sequence(values, theme, *, index=False, active=-1, bounds=None):
    cells = VGroup()
    width = max(.55, min(1.65, max(len(fmt(value)) for value in values) * .13 + .27))
    for i, value in enumerate(values):
        selected = i == active
        color = theme.accent if selected else theme.panel
        square = RoundedRectangle(width=width, height=.53, corner_radius=.07,
                                  color=theme.accent, stroke_width=1.1, fill_color=color,
                                  fill_opacity=1)
        text = label(fmt(value), theme, 24, bold=selected,
                     color=theme.background if selected else theme.text)
        if text.width > width - .1:
            text.scale_to_fit_width(width - .1)
        cell = VGroup(square, text)
        if index:
            cell.add(label(i, theme, 16, color=theme.muted).next_to(square, DOWN, buff=.09))
        if bounds and not bounds[0] <= i <= bounds[1]:
            cell.set_opacity(.30)
        cells.add(cell)
    columns = min(12, len(cells))
    return cells.arrange_in_grid(cols=columns, buff=.1)


def binary_panel(data, theme, frame):
    low, mid, high, result = frame
    cells = sequence(data["values"], theme, index=True, active=mid, bounds=(low, high))
    if result == "found":
        summary = f"Found {fmt(data['target'])} at index {mid}"
    elif result == "missing":
        summary = f"{fmt(data['target'])} is absent"
    else:
        summary = f"Index {mid} holds {fmt(data['values'][mid])}  ·  search {result}"
    return VGroup(cells, label(summary, theme, 23, color=theme.accent)).arrange(DOWN, buff=.25)


def bars(values, names, theme):
    widest = max(max(values), 1e-9)
    rows = VGroup()
    for i, (name, value) in enumerate(zip(names, values)):
        width = max(.02, 4 * value / widest)
        track = Rectangle(width=4, height=.3, stroke_width=0, fill_color=theme.panel, fill_opacity=1)
        bar = Rectangle(width=width, height=.3, stroke_width=0,
                        fill_color=theme.accent if i % 2 == 0 else theme.alt, fill_opacity=1)
        bar.align_to(track, LEFT)
        key = label(name, theme, 21).next_to(track, LEFT, buff=.16)
        amount = label(fmt(value), theme, 21).next_to(track, RIGHT, buff=.16)
        rows.add(VGroup(track, bar, key, amount))
    return rows.arrange(DOWN, center=True, buff=.14, aligned_edge=LEFT)


def make_visual(visual, theme, *, settled=False):
    kind, data = visual.kind, visual.data
    text = data.get("text", "")
    match kind:
        case "text" | "title":
            return label(text, theme, 57 if kind == "title" else 39,
                         bold=kind == "title", wrap=42)
        case "bullets":
            return VGroup(*(VGroup(Dot(radius=.05, color=theme.accent), label(item, theme, 32, wrap=39))
                            .arrange(RIGHT, buff=.22) for item in split_labels(text))
                          ).arrange(DOWN, aligned_edge=LEFT, buff=.23)
        case "box" | "callout":
            color = {"tip": theme.accent, "warning": theme.warn}.get(data.get("tone"), theme.text)
            return card(label(text, theme, 35, color=color, bold=True, wrap=40), theme, True)
        case "arrow":
            return flow((data["start"], data["end"]), theme)
        case "flowchart":
            return flow(split_labels(text), theme)
        case "table":
            return matrix(tuple(tuple(row.split("|")) for row in text.split(";")), theme)
        case "eq" | "step":
            equation = MathTypst if data["math"] == "typst" else MathTex
            derivation = VGroup(*(equation(line, color=theme.text, font_size=48)
                                  for line in text.splitlines() if line.strip()))
            return derivation.arrange(DOWN, buff=.27, aligned_edge=LEFT)
        case "plot":
            return plot(data["points"], theme, xlabel=data["xlabel"], ylabel=data["ylabel"],
                        discontinuity=True)
        case "vector":
            x, y = data["values"]
            view = plot(((0, 0), (x, y)), theme)
            view[1].set_opacity(0)
            view.add(Arrow(view.axes.c2p(0, 0), view.axes.c2p(x, y), buff=0, color=theme.accent))
            return view
        case "matrix" | "matmul":
            return matrix(data["values"], theme)
        case "code":
            return Code(code_string=text, language=data["lang"],
                        formatter_style="friendly" if theme.background == "#FFF8E9" else "monokai",
                        background="rectangle", paragraph_config={"font": "monospace", "font_size": 25})
        case "terminal":
            return card(label(text, theme, 29, color=theme.accent, mono=True), theme)
        case "array":
            return sequence(data["values"], theme, index=True)
        case "tree":
            labels, edges = data["labels"], data["edges"]
            positions = []
            for i in range(len(labels)):
                depth = (i + 1).bit_length() - 1
                index = i - (2 ** depth - 1)
                positions.append((4.8 * ((index + .5) / 2 ** depth - .5), -.91 * depth, 0))
            return graph(labels, edges, theme, positions)
        case "bsearch":
            frame = data["frames"][-1 if settled else 0]
            if settled and data["index"] is None:
                frame = (0, -1, -1, "missing")
            return binary_panel(data, theme, frame)
        case "neuralnet":
            return network(data["sizes"], theme)
        case "tokens":
            cells = sequence(data["labels"], theme, index=True)
            return VGroup(cells, label("Illustrative tokenizer", theme, 20, color=theme.muted)).arrange(DOWN, buff=.22)
        case "attend":
            view = matrix(data["values"], theme, data["labels"], data["labels"], heat=True)
            title = "Attention weights" + (" · illustrative vectors" if data["illustrative"] else "")
            return VGroup(label(title, theme, 23, color=theme.muted), view).arrange(DOWN, buff=.18)
        case "softmax":
            names = tuple(f"logit {fmt(value)}" for value in data["logits"])
            return VGroup(bars(data["probabilities"], names, theme),
                          label(f"Temperature {fmt(data['temp'])}", theme, 21, color=theme.muted)
                          ).arrange(DOWN, buff=.22)
        case _:
            return extra_visual(visual, theme, settled=settled)


def split_labels(text):
    return tuple(part.strip() for part in text.replace("\n", "|").split("|") if part.strip())


def timeline(overlay, states, seconds, *, interpolate=False):
    if not interpolate:
        current = -1

        def show_state(mob, alpha):
            nonlocal current
            index = min(len(states) - 1, int(alpha * len(states)))
            if index != current:
                mob.become(states[index])
                current = index

        return UpdateFromAlphaFunc(overlay, show_state, run_time=seconds, rate_func=linear)
    interval = seconds / len(states)
    segments = []
    for state in states:
        segments.extend((Transform(overlay, state, run_time=interval * .35, rate_func=linear),
                         Wait(interval * .65)))
    return Succession(*segments, run_time=seconds)


def plot_note(target, text, theme):
    bound = target.readout
    note = label(text, theme, 23, color=theme.alt)
    note.scale(min(1.3, bound.width / max(.01, note.width), bound.height / max(.01, note.height)))
    return note.move_to(bound)


def attach_effect(target, overlay):
    previous = getattr(target, "lessonsplice_effect", None)
    if previous is not None:
        target.remove(previous)
    target.lessonsplice_effect = overlay
    target.add(overlay)


def animate_effect(target, states, animations, seconds, settled):
    overlay = states[-1 if settled else 0].copy()
    attach_effect(target, overlay)
    if not settled:
        animations.append(timeline(overlay, states, seconds))


def animate_visual(scene, event, animations, seconds, theme, *, settled=False):
    kind, data = event.visual.kind, event.visual.data
    if "id" in data:
        key = data["id"]
        scene.insert(key, event.visual, event.cue.slot or ("top" if kind == "title" else None))
        scene.reflow()
        mob = scene.visuals[key]
        if kind == "step" and len(mob) > 1:
            animations.append(LaggedStart(*(FadeIn(part) for part in mob), lag_ratio=.8,
                                          run_time=min(seconds, len(mob) * .65)))
        elif kind == "bsearch":
            states = list(data["frames"])
            if data["index"] is None:
                states.append((0, -1, -1, "missing"))
            from .render import fit
            position = scene.content_rect(key)
            targets = [fit(binary_panel(data, theme, frame), position, max_scale=1.65) for frame in states]
            animations.append(timeline(mob, targets, seconds))
        elif "frames" in data and data["frames"] or kind == "lintransform":
            from .render import fit
            states = data["frames"] if "frames" in data else (True, False)
            position = scene.content_rect(key)
            targets = [fit(extra_state(kind, data, frame, theme), position, max_scale=1.65) for frame in states]
            animations.append(timeline(mob, targets, seconds, interpolate=kind == "lintransform"))
        else:
            animations.append(FadeIn(mob, shift=.12 * UP, run_time=min(.4, seconds)))
        return
    target = scene.visuals.get(data.get("target"))
    match kind:
        case "clear":
            keys = tuple(scene.visuals) if data["target"] == "all" else (data["target"],)
            for key in keys:
                animations.append(FadeOut(scene.visuals.pop(key), run_time=min(.4, seconds)))
                scene.slots.pop(key)
        case "morph":
            source = scene.visuals.pop(data["source"])
            scene.slots.pop(data["source"])
            animations.append(ReplacementTransform(source, target, run_time=min(.75, seconds)))
        case "highlight":
            frame = SurroundingRectangle(target, color=theme.alt, buff=.065, stroke_width=2.4)
            animations.append(Succession(FadeIn(frame, run_time=.24 * seconds),
                                         Wait(.52 * seconds), FadeOut(frame, run_time=.24 * seconds)))
        case "zoom":
            animations.append(Indicate(target, color=theme.alt, scale_factor=1.09,
                                       run_time=min(seconds, .85)))
        case "run":
            states = [SurroundingRectangle(target.code_lines[line-1], color=theme.alt,
                                           stroke_width=2.5, buff=.055) for line in data["frames"]]
            animate_effect(target, states, animations, seconds, settled)
        case "descend":
            positions = [target.axes.c2p(*point) for point in data["frames"]]
            states = []
            for i, position in enumerate(positions):
                path = VGroup(*(Line(a, b, color=theme.alt, stroke_width=3)
                                for a, b in zip(positions[:i], positions[1:i+1])))
                path.add(Dot(position, radius=.095, color=theme.alt))
                x, y = data["frames"][i]
                note = plot_note(target, f"step {i}   weight = {fmt(x)}   loss = {fmt(y)}", theme)
                states.append(VGroup(path, note))
            animate_effect(target, states, animations, seconds, settled)
        case "forward":
            states = []
            for i, values in enumerate(data["frames"]):
                highlighted = VGroup()
                for j, layer in enumerate(data["frames"][:i+1]):
                    for node, value in zip(target.layers[j], layer):
                        mark = Dot(node.get_center(), radius=node.width * .38, color=theme.alt)
                        value = label(fmt(value), theme, 16).next_to(node, RIGHT, buff=.055)
                        highlighted.add(mark, value)
                states.append(highlighted)
            animate_effect(target, states, animations, seconds, settled)
        case _:
            animate_extra(scene, event, target, animations, seconds, theme, settled=settled)


def scatter(points, theme, *, groups=(), names=(), centers=(), weights=None):
    canvas = plot(points, theme)
    canvas[1].set_opacity(0)
    colors = (theme.accent, theme.alt, theme.warn, theme.muted)
    for i, (x, y) in enumerate(points):
        color = colors[groups[i] % len(colors)] if groups else theme.accent
        pt = Dot(canvas.axes.c2p(x, y), radius=.07, color=color)
        canvas.add(pt)
        if names:
            canvas.add(label(names[i], theme, 18).next_to(pt, UP + RIGHT, buff=.04))
    for i, center in enumerate(centers):
        canvas.add(Circle(radius=.135, color=colors[i % len(colors)], stroke_width=3)
                   .move_to(canvas.axes.c2p(*center)))
    if weights:
        a, b, c = weights
        lowx, highx, _ = canvas.axes.x_range
        lowy, highy, _ = canvas.axes.y_range
        intersections = []
        if b:
            intersections.extend((x, -(a*x+c)/b) for x in (lowx, highx) if lowy <= -(a*x+c)/b <= highy)
        if a:
            intersections.extend((-(b*y+c)/a, y) for y in (lowy, highy) if lowx <= -(b*y+c)/a <= highx)
        if len(intersections) > 1:
            canvas.add(Line(*(canvas.axes.c2p(*point) for point in intersections[:2]), color=theme.warn))
    return canvas


def annotated(mob, note, theme):
    return VGroup(mob, label(note, theme, 21, color=theme.muted, wrap=55)).arrange(DOWN, buff=.21)


def geometry(data, theme):
    points = data["points"]
    raw = [np.array([x, y, 0.]) for x, y in points]
    size = max(np.ptp(np.asarray(raw), axis=0))
    vectors = [pt * (3.6 / size if size else 1) for pt in raw]
    first = vectors[0]
    dots = VGroup(*(Dot(pos, color=theme.accent, radius=.07) for pos in vectors))
    match data["shape"]:
        case "line":
            shape = Line(first, vectors[1], color=theme.accent)
        case "polygon":
            shape = Polygon(*vectors, color=theme.accent, fill_color=theme.accent, fill_opacity=.16)
        case "circle":
            shape = Circle(radius=np.linalg.norm(vectors[1] - first), color=theme.accent).move_to(first)
        case "angle":
            from manim import Angle
            a, vertex, b = vectors[:3]
            first_line, second_line = Line(vertex, a, color=theme.accent), Line(vertex, b, color=theme.accent)
            va, vb = a - vertex, b - vertex
            cosine = float(np.dot(va, vb) / (np.linalg.norm(va) * np.linalg.norm(vb)))
            degrees = math.degrees(math.acos(max(-1, min(1, cosine))))
            angle = VGroup()
            if 0.001 < degrees < 179.999:
                if np.cross(va, vb)[2] < 0:
                    first_line, second_line = second_line, first_line
                angle.add(Angle(first_line, second_line, radius=.42, color=theme.alt))
            shape = VGroup(first_line, second_line, angle)
            return annotated(VGroup(shape, dots), f"{degrees:.2f}°", theme)
        case _:
            shape = VGroup()
    return VGroup(shape, dots)


def extra_state(kind, data, frame, theme):
    match kind:
        case "lintransform":
            points = data["before" if frame else "after"]
            max_length = max(1, *(abs(v) for line in data["after"] + data["before"] for point in line for v in point))
            scale = 1.5 / max_length
            colored = VGroup(*(Line((a[0]*scale, a[1]*scale, 0), (b[0]*scale, b[1]*scale, 0),
                                    color=theme.alt if i in (2, 7) else theme.accent,
                                    stroke_width=2) for i, (a, b) in enumerate(points)))
            return annotated(colored, "Linear map", theme)
        case "stack" | "queue":
            values, detail = frame
            if kind == "stack" and values:
                cells = VGroup(*(card(label(fmt(value), theme, 26), theme, True)
                                 for value in reversed(values))).arrange(DOWN, buff=.07)
            else:
                cells = sequence(values, theme) if values else card(label("Empty", theme), theme)
            order = "Top first" if kind == "stack" else "Front to back"
            return annotated(cells, f"{order}  ·  {detail}", theme)
        case "sort":
            values, active = frame
            return annotated(sequence(values, theme, index=True, active=active), "Insertion sort", theme)
        case "vars" | "recursion":
            return card(label(frame, theme, 32, mono=True, wrap=40), theme, True)
        case "temperature":
            temp, values = frame
            names = tuple(f"logit {fmt(value)}" for value in data["logits"])
            return annotated(bars(values, names, theme), f"Temperature {fmt(temp)}", theme)
        case "kmeans":
            centers, groups = frame
            canvas = scatter(data["points"], theme, groups=groups, centers=centers)
            return annotated(canvas, "Illustrative points" if data["illustrative"] else "Cluster centroids circled", theme)
        case "diffusion":
            alpha, values = frame
            return annotated(matrix(values, theme, heat=True),
                             f"Illustrative noise  ·  signal weight α = {fmt(alpha)}", theme)
        case "gridworld":
            grid = matrix(tuple(tuple(row) for row in data["rows"]), theme)
            width = len(data["rows"][0])
            for x, y in frame:
                grid[y*width+x][0].set_fill(theme.accent, opacity=.48)
            detail = f"Shortest path  ·  {len(frame)-1} moves" if frame else "No route between S and G"
            return annotated(grid, detail, theme)
        case _:
            raise ValueError(f"no frames for {kind}")


def extra_visual(visual, theme, *, settled=False):
    kind, data = visual.kind, visual.data
    if data.get("frames"):
        return extra_state(kind, data, data["frames"][-1 if settled else 0], theme)
    match kind:
        case "image":
            from PIL import Image

            with Image.open(data["file"], formats=("PNG", "JPEG", "WEBP")) as image:
                image.thumbnail((1920, 1920))
                pixels = np.asarray(image.convert("RGBA"))
            return ImageMobject(pixels)
        case "compare":
            return VGroup(*(card(label(data[key], theme, 30, wrap=24), theme, True)
                            for key in ("left", "right"))).arrange(RIGHT, buff=.35)
        case "timeline" | "linkedlist":
            return flow(split_labels(data["text"]), theme)
        case "numberline":
            from manim import NumberLine
            values = data["values"]
            lo, hi = min(values) - 1, max(values) + 1
            axis = NumberLine(x_range=[lo, hi, (hi-lo)/5], length=5,
                              include_tip=True, include_ticks=False, color=theme.muted)
            marks = VGroup()
            for i, value in enumerate(sorted(set(values))):
                dot = Dot(axis.n2p(value), color=theme.accent)
                marks.add(dot, label(fmt(value), theme, 20).next_to(dot, UP if i % 2 == 0 else DOWN, buff=.12))
            return VGroup(axis, marks)
        case "limit":
            view = matrix(data["values"], theme, col_names=("ε", "left", "right"))
            return annotated(view, f"Approaching x = {fmt(data['at'])}", theme)
        case "lintransform":
            return extra_state(kind, data, not settled, theme)
        case "geometry":
            return geometry(data, theme)
        case "graph":
            return graph(data["labels"], data["edges"], theme)
        case "dist":
            if "points" in data:
                return plot(data["points"], theme, ylabel="density")
            return bars(data["counts"], data["labels"], theme)
        case "prob_tree":
            p, q = data["p"], data["q"]
            nodes = ("Start", f"{p:.2f}", f"{1-p:.2f}", *(f"{v:.2f}" for v in data["leaves"]))
            return annotated(graph(nodes, ((0, 1), (0, 2), (1, 3), (1, 4), (2, 5), (2, 6)), theme,
                                   ((0, 1.2, 0), (-1.2, 0, 0), (1.2, 0, 0),
                                    (-1.8, -1.2, 0), (-.6, -1.2, 0), (.6, -1.2, 0), (1.8, -1.2, 0))),
                             f"Independent trials  ·  second success p = {q:.2f}", theme)
        case "diff":
            lines = VGroup(*(label(line, theme, 27, mono=True,
                                   color=theme.warn if line.startswith("-") else
                                   theme.accent if line.startswith("+") else theme.text)
                             for line in data["lines"])).arrange(DOWN, aligned_edge=LEFT, buff=.09)
            return card(lines, theme)
        case "stack" | "queue":
            return extra_state(kind, data, (data["values"], "Initial state"), theme)
        case "hashmap":
            return annotated(matrix(data["values"], theme, col_names=("Bucket", "Keys")),
                             "Illustrative hash  ·  sum of UTF-8 bytes modulo bucket count", theme)
        case "bigo":
            return annotated(plot(data["points"], theme, xlabel="n", ylabel="cost", series=data["series"]),
                             "1 · log₂ n · n · n²  (constant, logarithmic, linear, quadratic)", theme)
        case "losscurve":
            return plot(data["points"], theme, xlabel="step", ylabel="loss")
        case "embed":
            canvas = scatter(data["points"], theme, names=split_labels(data["text"]))
            return annotated(canvas, "Illustrative embeddings" if data["illustrative"] else "Supplied embeddings", theme)
        case "transformer":
            return flow(("Input", "Self-attention", "Add + norm", "Feed-forward", "Add + norm"), theme)
        case "convolve":
            panels = []
            for name, key in (("Input", "grid"), ("Kernel", "kernel"), ("Output", "values")):
                panels.append(annotated(matrix(data[key], theme), name, theme))
            return VGroup(*panels).arrange(RIGHT, buff=.3)
        case "decision_boundary":
            canvas = scatter(data["points"], theme, groups=data["groups"], weights=data["weights"])
            return annotated(canvas, "Illustrative points" if data["illustrative"] else "Linear classifier", theme)
        case "overfit":
            canvas = plot(data["points"], theme, series=data["series"])
            canvas.add(*(Dot(canvas.axes.c2p(*point), radius=.07, color=theme.warn) for point in data["sample"]))
            return annotated(canvas, "Illustrative data  ·  truth, interpolant and noisy samples", theme)
        case "confusion":
            view = matrix(data["values"], theme, data["labels"], data["labels"])
            return annotated(view, f"Truth by predicted class  ·  accuracy {data['accuracy']:.1%}", theme)
        case "rag":
            ranking = matrix(tuple((item, fmt(score)) for item, score in data["ranked"]), theme,
                             col_names=("Passage", "Similarity"))
            stages = flow(("Query", "Retrieve", "Build prompt"), theme)
            return VGroup(stages, ranking).arrange(DOWN, buff=.36)
        case "agent_loop":
            return flow(("Observe", "Decide", "Act", "Check"), theme, cycle=True)
        case "gridworld":
            return extra_state(kind, data, (), theme)
        case _:
            raise ValueError(f"no view for {kind}")


def animate_extra(scene, event, target, animations, seconds, theme, *, settled=False):
    kind, data = event.visual.kind, event.visual.data
    match kind:
        case "focus":
            for mob in scene.visuals.values():
                if mob is not target:
                    original = mob.copy()
                    dimmed = mob.copy().set_opacity(.24)
                    animations.append(Succession(Transform(mob, dimmed, run_time=seconds*.22),
                                                 Wait(seconds*.56),
                                                 Transform(mob, original, run_time=seconds*.22)))
        case "transition":
            if data["style"] == "fade":
                from manim import config
                curtain = Rectangle(width=config.frame_width, height=config.frame_height,
                                    stroke_width=0, fill_color=theme.background, fill_opacity=1)
                curtain.set_z_index(20)
                animations.append(Succession(FadeIn(curtain, run_time=seconds/2),
                                             FadeOut(curtain, run_time=seconds/2)))
        case "tangent" | "area" | "riemann":
            axes = target.axes
            x0, x1, _ = axes.x_range
            y0, y1, _ = axes.y_range
            base = max(y0, min(0, y1))
            if kind == "tangent":
                x, y = data["point"]
                slope = data["slope"]
                a, b = max(x0, x - (x1-x0)*.26), min(x1, x + (x1-x0)*.26)
                if slope:
                    limits = sorted((x+(y0-y)/slope, x+(y1-y)/slope))
                    a, b = max(a, limits[0]), min(b, limits[1])
                overlay = VGroup(Line(axes.c2p(a, y+(a-x)*slope), axes.c2p(b, y+(b-x)*slope), color=theme.alt),
                                 Dot(axes.c2p(x, y), color=theme.alt))
                note = f"slope ≈ {fmt(slope)}"
            elif kind == "area":
                points = data["points"]
                vertices = [axes.c2p(points[0][0], base), *(axes.c2p(x, y) for x, y in points),
                            axes.c2p(points[-1][0], base)]
                overlay = VGroup(Polygon(*vertices, color=theme.alt, stroke_width=1,
                                         fill_color=theme.alt, fill_opacity=.24))
                note = f"signed area ≈ {fmt(data['area'])}"
            else:
                overlay = VGroup(*(Polygon(axes.c2p(x, base), axes.c2p(x+width, base),
                                           axes.c2p(x+width, y), axes.c2p(x, y), color=theme.alt,
                                           stroke_width=1, fill_color=theme.alt, fill_opacity=.25)
                                   for x, width, y in data["rectangles"]))
                note = f"midpoint sum = {fmt(data['area'])}"
            overlay.add(plot_note(target, note, theme))
            attach_effect(target, overlay)
            if not settled:
                animations.append(FadeIn(overlay, run_time=min(.55, seconds)))
        case "backprop":
            note = label(f"Illustrative weights · loss {fmt(data['loss'])}", theme, 20, color=theme.warn)
            note.next_to(target, UP, buff=.07)
            states = []
            for i, gradients in enumerate(data["frames"]):
                layer = target.layers[-i-1]
                mark = SurroundingRectangle(layer, color=theme.alt, buff=.07, stroke_width=2)
                magnitude = max(abs(value) for row in gradients for value in row)
                values = label(f"max |gradient| = {fmt(magnitude)}", theme, 19, color=theme.alt)
                values.next_to(target, DOWN, buff=.09)
                states.append(VGroup(mark, values, note.copy()))
            animate_effect(target, states, animations, seconds, settled)
        case _:
            raise ValueError(f"no animation for {kind}")
