"""Triton row-wise softmax template.

This file is a template for Coding Agents. It is not a measured kernel.
Fill in launch wrapper, shape guards, and tests in the task workspace.
"""
import triton
import triton.language as tl


@triton.jit
def _softmax_kernel(x_ptr, y_ptr, stride_xm: tl.constexpr, stride_ym: tl.constexpr, M: tl.constexpr, N: tl.constexpr, BLOCK_N: tl.constexpr):
    row = tl.program_id(0)
    cols = tl.arange(0, BLOCK_N)
    mask = cols < N
    x = tl.load(x_ptr + row * stride_xm + cols, mask=mask, other=-float("inf"))
    x = x - tl.max(x, axis=0)
    num = tl.exp(x)
    den = tl.sum(num, axis=0)
    y = num / den
    tl.store(y_ptr + row * stride_ym + cols, y, mask=mask)
