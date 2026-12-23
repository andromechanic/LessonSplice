"""Vector cast and performance animation for the Manim backend."""

import math

import numpy as np
from manim import (
    Circle, Ellipse, Line, Polygon, RoundedRectangle, VGroup, VMobject,
    UpdateFromAlphaFunc, linear, there_and_back,
)

INK = "#192737"
CREAM = "#FFF6E6"


def p(x, y):
    return np.array([x, y, 0.0])


def disc(radius, color, x=0, y=0):
    return Circle(radius=radius, fill_color=color, fill_opacity=1, stroke_width=0).move_to(p(x, y))


def pill(width, height, color, x=0, y=0, radius=.12, stroke=0):
    return RoundedRectangle(width=width, height=height, corner_radius=radius,
                            color=INK, stroke_width=stroke, fill_color=color,
                            fill_opacity=1).move_to(p(x, y))


def poly(points, color):
    return Polygon(*(p(x, y) for x, y in points), color=INK, stroke_width=2,
                   fill_color=color, fill_opacity=1)


def line(ax, ay, bx, by, color=INK, width=3):
    return Line(p(ax, ay), p(bx, by), color=color, stroke_width=width)


def blob(color, points):
    shape = VMobject(stroke_width=2, stroke_color=INK, fill_color=color, fill_opacity=1)
    shape.set_points_smoothly([p(*point) for point in (*points, points[0])])
    return shape


def body_parts(spec):
    color = spec.color
    back, face = VGroup(), VGroup()
    match spec.shape:
        case "robot":
            body = pill(1.15, .88, color, radius=.28, stroke=2)
            face.add(pill(.84, .47, INK, y=.05, radius=.16))
            face.add(disc(.04, CREAM, -.16, -.29), disc(.035, "#F4AA69", 0, -.29))
        case "drop":
            body = blob(color, ((0, .58), (.45, .24), (.54, -.22),
                                (0, -.47), (-.54, -.22), (-.36, .22)))
        case "owl":
            body = blob(color, ((-.55, .48), (-.24, .35), (0, .44), (.24, .35),
                                (.55, .48), (.55, -.19), (0, -.48), (-.55, -.19)))
            face.add(Ellipse(width=.65, height=.39, fill_color="#EED9F9", fill_opacity=1,
                             stroke_width=0).move_to(p(0, -.22)))
        case "cat":
            body = pill(1.12, .86, color, radius=.29, stroke=2)
            back.add(poly(((-.56, .2), (-.49, .64), (-.1, .34)), color),
                     poly(((.56, .2), (.49, .64), (.1, .34)), color))
            face.add(pill(.77, .48, "#C7D9FB", y=.04, radius=.17))
        case "jagged":
            body = poly(((0, .46), (.24, .63), (.33, .36), (.65, .35), (.51, .12),
                         (.65, -.24), (.31, -.23), (.2, -.55), (0, -.34),
                         (-.35, -.51), (-.37, -.25), (-.68, -.21), (-.51, .07),
                         (-.66, .34), (-.33, .26), (-.21, .58)), color)
        case "cube":
            body = poly(((-.55, -.4), (.29, -.52), (.29, .32), (-.55, .43)), color)
            face.add(poly(((.29, -.52), (.57, -.31), (.57, .53), (.29, .32)), "#55A9CE"),
                     poly(((-.55, .43), (.29, .32), (.57, .53), (-.27, .65)), "#BDFAFF"))
        case "hiker":
            body = blob(color, ((0, .5), (.48, .29), (.58, -.16),
                                (0, -.48), (-.58, -.16), (-.48, .29)))
            face.add(pill(.84, .15, "#776548", y=.38, radius=.06))
            face.add(pill(.59, .26, "#776548", y=.49, radius=.09))
        case "dot":
            body = disc(.35, color)
        case _:
            body = disc(.49, color)
    return back, body, face


def accessory_parts(spec):
    back, front = VGroup(), VGroup()
    match spec.accessory:
        case "antenna":
            back.add(line(0, .37, .13, .64), disc(.10, "#F6BE79", .13, .66))
        case "backpack":
            back.add(pill(.5, .61, "#905BB1", -.39, -.05, stroke=2))
            front.add(line(-.38, .04, -.33, -.29, "#905BB1", 5))
        case "glasses":
            front.add(*(Circle(radius=.19, color=INK, stroke_width=2).move_to(p(x, .1))
                        for x in (-.2, .2)), line(-.03, .12, .03, .12))
        case "laptop":
            front.add(pill(.67, .29, INK, .12, -.35, .065),
                      pill(.77, .065, "#F5D089", .12, -.48, .026),
                      disc(.039, "#85ACFA", .12, -.35))
        case "sparks":
            back.add(disc(.065, "#F7CC76", -.61, .54), disc(.053, spec.color, .65, .48))
        case "grid":
            for x in (-.28, -.02):
                front.add(line(x, -.42, x, .36, "#3987A6", 1))
            front.add(line(-.55, -.18, .29, -.30, "#3987A6", 1),
                      line(-.55, .04, .29, -.08, "#3987A6", 1),
                      line(.42, -.42, .42, .43, "#317791", 1),
                      line(.30, -.24, .57, -.04, "#317791", 1),
                      line(.30, .04, .57, .24, "#317791", 1),
                      line(-.3, .4, -.02, .62, "#63B6C9", 1),
                      line(-.03, .36, .25, .58, "#63B6C9", 1))
        case "stick":
            front.add(line(.43, -.51, .66, .35, "#A4663D", 5), disc(.046, CREAM, .64, .27))
        case "orbit":
            back.add(disc(.09, spec.color, -.42, .28), disc(.05, spec.color, .46, -.05),
                     disc(.08, "#E6F7B6", .37, .36))
    return back, front


def gesture_props(gesture, color):
    props = VGroup()
    match gesture:
        case "sip_coffee":
            handle = Circle(radius=.07, color=CREAM, stroke_width=2).move_to(p(.61, -.02))
            props.add(handle, pill(.20, .17, CREAM, .50, -.03, .045))
        case "chalk_write" | "debug":
            props.add(line(.64, .17, .80, .30, CREAM, 4), disc(.035, color, .82, .32))
        case "think_tokens":
            props.add(*(pill(.13, .12, tint, x, y, .035)
                        for x, y, tint in ((.42, .51, CREAM), (.57, .64, color), (.73, .58, CREAM))))
        case "predict" | "aha" | "qed":
            x, y = .64, .45
            tips = tuple((x + r * math.cos(i * math.pi / 4), y + r * math.sin(i * math.pi / 4))
                         for i in range(8) for r in ((.14 if i % 2 == 0 else .045),))
            props.add(poly(tips, "#F6BE79"))
        case "scan":
            props.add(line(-.29, .10, .29, .10, "#F6BE79", 2.5))
        case "hold":
            props.add(pill(.31, .26, "#F3C37E", .46, .12, .055, stroke=2))
    return props


EXPRESSION = {
    "neutral": (1, 0, .1), "happy": (.84, -.13, .55), "excited": (1.2, -.16, .8),
    "curious": (1.01, -.38, .18), "confused": (.8, .43, -.21),
    "surprised": (1.26, -.16, 1), "sad": (.67, .38, -.55),
    "worried": (1.04, .43, -.35), "angry": (.64, -.56, -.43),
    "proud": (.64, -.15, .5), "sleepy": (.28, .05, .05),
    "determined": (.71, -.42, .18),
}


class Rig(VGroup):
    """Shared body, arms, expression and gaze for every character."""

    def __init__(self, spec, mood="neutral", gaze=0, gesture=""):
        back, self.body, mask = body_parts(spec)
        accessory_back, self.accessory = accessory_parts(spec)
        openness, tilt, smile = EXPRESSION[mood]
        screen = spec.eyes == "screen"
        self.eyes, self.pupils, self.brows, self.arms = (VGroup() for _ in range(4))
        for side in (-1, 1):
            x = side * (.15 if spec.shape == "dot" else .20)
            eye = Ellipse(width=.20, height=.23 * openness, stroke_width=0,
                          fill_color="#91F4D9" if screen else CREAM, fill_opacity=1)
            if mood == "curious" and side == -1:
                eye.stretch(1.23, 1)
            eye.move_to(p(x, .09))
            self.eyes.add(eye)
            pupil = disc(.044 if screen else .054, INK, x + .035 * gaze, .09 + .014 * abs(gaze))
            if openness < .5:
                pupil.set_opacity(0)
            self.pupils.add(pupil)
            brow = line(x - .09, .28, x + .09, .28, "#91F4D9" if screen else INK, 2)
            self.brows.add(brow.rotate(tilt * side))
            if spec.shape == "dot":
                continue
            raised = gesture in {"wave", "point", "raise_hand", "celebrate", "aha", "qed",
                                 "chalk_write", "predict", "shrug", "hold", "scratch_head", "facepalm",
                                 "sip_coffee", "adjust_glasses", "debug"}
            if gesture in {"point", "predict", "chalk_write", "raise_hand", "sip_coffee", "hold", "debug"}:
                raised = raised and side == (-1 if gesture == "point" and gaze < 0 else 1)
            arm_x = side * (.71 if raised else .59)
            arm_y = .18 if raised else -.23
            self.arms.add(line(side * .4, -.1, arm_x, arm_y, spec.color, 7),
                          disc(.079, spec.color, arm_x, arm_y))
        mouth_color = CREAM if screen else INK
        closed = VMobject(stroke_width=2.6, stroke_color=mouth_color)
        closed.set_points_smoothly([p(-.11, -.13), p(0, -.13 - .10 * smile), p(.11, -.13)])
        opened = Ellipse(width=.18, height=.16, fill_color=mouth_color,
                         fill_opacity=0, stroke_width=0).move_to(p(0, -.15))
        if mood in {"surprised", "excited"}:
            closed.set_stroke(opacity=0)
            opened.set_fill(opacity=1)
        self.mouth = VGroup(closed, opened)
        mask.add(gesture_props(gesture, spec.color))
        super().__init__(back, accessory_back, self.arms, self.body, mask, self.accessory,
                         self.eyes, self.pupils, self.brows, self.mouth, VGroup())


GESTURES = {
    "predict": "point", "scan": "look", "think_tokens": "think", "reboot": "blink",
    "raise_hand": "raise_hand", "scratch_head": "scratch_head", "aha": "jump",
    "chalk_write": "chalk_write", "adjust_glasses": "nod", "qed": "celebrate",
    "type": "tap", "run": "jump", "debug": "shake", "sip_coffee": "nod",
    "sneak": "sneak", "scramble": "shake", "multiply": "copies", "squashed": "squash",
    "reshape": "stretch", "split": "copies", "stack": "stack", "step_down": "sneak",
    "roll": "spin", "stuck": "shake", "escape": "jump", "swarm": "copies",
    "cluster": "cluster", "line_up": "stack",
}


def perform(rig, seconds, talking=False, action="", destination=None):
    """Animate independent body and face motions in a single update."""
    action = GESTURES.get(action, action)
    original = rig.copy()
    origin = original.get_center()
    amplitude = original.height
    copies = []
    if action in {"copies", "stack", "cluster"}:
        copies = [disc(.11 * amplitude, rig.body.get_fill_color()) for _ in range(4)]
        original[-1].add(*copies)

    def update(mob, alpha):
        mob.become(original)
        elapsed = alpha * seconds
        burst = there_and_back(alpha)
        if action == "spin":
            mob.rotate(math.tau * alpha)
        elif action == "jump" or action == "celebrate":
            mob.shift(p(0, .20 * amplitude * burst))
        elif action in {"wave", "shake", "tap", "sneak"}:
            mob.rotate(.18 * math.sin(math.tau * 3 * alpha) * burst)
        elif action in {"nod", "shrug", "facepalm", "scratch_head", "blink", "think"}:
            mob.shift(p(0, -.10 * amplitude * burst))
        elif action == "squash":
            mob.stretch(1 - .55 * burst, 1)
        elif action == "stretch":
            mob.stretch(1 + .40 * burst, 0)
        elif action in {"grow", "shrink"}:
            mob.scale(1 + (.27 if action == "grow" else -.32) * burst)
        else:
            mob.scale(1 + .025 * math.sin(elapsed * 3.5))
        if action == "move" and destination is not None:
            mob.shift((destination - origin) * alpha)
        if talking:
            openness = abs(math.sin(elapsed * 12.5))
            closed, opened = mob[-2]
            closed.set_stroke(opacity=float(openness < .28))
            opened.set_fill(opacity=float(openness >= .28)).stretch(.4 + .7 * openness, 1)
        if elapsed % 2.65 > 2.53 or (action == "blink" and .28 < alpha < .73):
            mob[-5].stretch(.15, 1)
            mob[-4].set_opacity(0)
        for index, item in enumerate(mob[-1]):
            angle = index * math.tau / len(copies)
            x, y = ((index - 1.5) * .22, .45) if action == "stack" else (math.cos(angle), math.sin(angle))
            item.move_to(origin + p(x, y) * amplitude * (.3 + .45 * burst)).set_opacity(burst)

    return UpdateFromAlphaFunc(rig, update, run_time=seconds, rate_func=linear)
