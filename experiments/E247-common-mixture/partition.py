"""Construct a separating partition from nominated rational date weights."""

from fractions import Fraction as F

from certificate import MAX_CELLS, THRESHOLD, CellBounds, active_block
from record import guard


def partition(targets, date_weights, start=None):
    proof = {"date_weights": date_weights}
    w, curves, tail = active_block(targets, proof)
    cells = []
    todo = [(0, 0)]
    evaluator = CellBounds(w, curves)
    evaluated = 0
    while todo:
        guard(start)
        if evaluated >= MAX_CELLS:
            return None
        level, i = todo.pop()
        step = tail * F(1, 1 << level)
        bound = evaluator.upper(i * step, (i + 1) * step)
        evaluated += 1
        if bound < THRESHOLD:
            cells.append([level, i, bound])
        elif level >= 64:
            return None
        else:
            todo.extend(((level + 1, 2 * i + 1), (level + 1, 2 * i)))
    return {**proof, "cutoff": str(tail), "cells": cells}
