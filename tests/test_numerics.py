import math

import pytest

from lessonsplice import numerics as n
from lessonsplice.script import parse
from lessonsplice.validate import compile_movie


@pytest.mark.parametrize("expr", ["().__class__", "unknown(x)", "sin(x, x)", "(x for x in y)", "x[0]"])
def test_expression_rejects_non_math(expr):
    with pytest.raises(ValueError):
        n.expression(expr)


def test_plot_and_gradient_descent():
    fn = n.expression("(x-3)**2")
    assert n.sample(fn, (-1, 7))[50] == (3, 0)
    steps = n.descent(fn, -.5, .2, 10)
    assert steps[1][0] == pytest.approx(.9)
    assert steps[-1][0] == pytest.approx(3 - 3.5 * .6**10)
    assert all(a[1] > b[1] for a, b in zip(steps, steps[1:]))


def test_matrix_and_attention():
    assert n.product(((1, 2), (3, 4)), ((2, 0), (0, 2))) == ((2, 4), (6, 8))
    assert n.attention(((1, 0),), ((1, 0), (0, 1)))[0] == pytest.approx(
        (math.exp(1 / math.sqrt(2)) / (1 + math.exp(1 / math.sqrt(2))), .33023845)
    )
    assert n.softmax((1001, 1000, 999)) == pytest.approx((.66524096, .24472847, .09003057))


def test_search_and_forward():
    index, trace = n.binary_search((1, 3, 5, 7, 9), 7)
    assert index == 3
    assert trace == ((0, 2, 4, "right"), (3, 3, 4, "found"))
    assert n.binary_search((1, 3, 5), 2)[0] is None
    assert n.forward((((1, -1),),), (1, 1)) == ((1, 1), (.5,))


def test_sort_convolution_and_clusters():
    assert n.insertion_sort((3, 2, 1))[-1] == ((1, 2, 3), 0)
    assert n.convolution(((1, 2, 3), (4, 5, 6)), ((1, -1),)) == ((-1, -1), (-1, -1))
    centers, labels = n.cluster(((0, 0), (4, 4), (1, 1), (5, 5)), 2)[-1]
    assert centers == ((.5, .5), (4.5, 4.5))
    assert labels == (0, 1, 0, 1)


def test_gradient_agrees_with_squared_loss_difference():
    weights = (((.4, -.1),),)
    inputs = (.5, 2)
    target = (1,)
    loss, gradients = n.backprop(weights, n.forward(weights, inputs), target)
    h = .000001
    perturbed = (((.4 + h, -.1),),)
    changed, _ = n.backprop(perturbed, n.forward(perturbed, inputs), target)
    assert gradients[0][0][0] == pytest.approx((changed - loss) / h, rel=1e-5)


def data_for(source):
    movie = parse(f'video "Numerics"\nscene test\n{source}')
    plans, issues = compile_movie(movie)
    assert not issues
    return plans[0].beats[-1][-1].visual.data


def test_math_visual_values():
    assert data_for('plot g "x**2"\ntangent g at=2')["slope"] == pytest.approx(4)
    assert data_for('plot g "x**2"\nriemann g 0..1 slices=4')["area"] == pytest.approx(.328125)
    assert data_for('plot g "x"\narea g -1..1')["area"] == pytest.approx(0)
    assert data_for('limit n "(x**2-1)/(x-1)" at=1')["values"][-1][1:] == pytest.approx((1.9999, 2.0001))
    assert data_for('dist d 0,0,1,1,2 bins=2')["counts"] == (2, 3)
    assert data_for('prob_tree b .3 .4')["leaves"] == pytest.approx((.12, .18, .28, .42))
    assert data_for('lintransform g "2,0;0,2"')["after"][0] == ((-4, -4), (-4, 4))


def test_computed_data_displays():
    assert data_for('queue q 1,2 ops="enqueue:3|dequeue"')["frames"][-1][0] == (2, 3)
    assert data_for('stack s 1,2 ops="push:3|pop"')["frames"][-1][0] == (1, 2)
    assert data_for("recursion r 5")["frames"][-1] == "5! = 120"
    assert data_for("confusion c 0,1,1,0 0,1,0,0")["accuracy"] == .75
    assert data_for('decision_boundary d "0,0;3,3" 1,1,-2')["groups"] == (0, 1)
    assert len(data_for('gridworld g "S.#.|..#.|...G"')["frames"][-1]) == 6
    assert data_for('diffusion a "1,0;0,1"')["frames"][0][1] == ((1, 0), (0, 1))
    assert data_for('rag r "red planet" "Mars red planet|blue sky"')["ranked"][0][0] == "Mars red planet"
