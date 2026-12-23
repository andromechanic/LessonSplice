import math

import pytest

from chalkcast import numerics as n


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
