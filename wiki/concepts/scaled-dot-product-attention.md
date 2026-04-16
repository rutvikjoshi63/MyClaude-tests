---
title: "Scaled Dot-Product Attention"
type: concept
domain: "deep learning"
created: 2026-04-12
updated: 2026-04-12
tags: [deep-learning, attention, transformer]
aliases: [SDPA, dot-product attention]
---

# Scaled Dot-Product Attention

## Definition

Scaled dot-product attention is the specific attention formulation used in the [[transformer-architecture]]. It computes attention weights by taking the dot product of queries with keys, scaling by 1/sqrt(d_k), applying softmax, and multiplying by values. The formula is: `Attention(Q, K, V) = softmax(QK^T / sqrt(d_k)) V`.

## Background

Dot-product attention (without scaling) was known prior to the Transformer. The authors of "[[attention-is-all-you-need|Attention Is All You Need]]" added the scaling factor to address a practical problem: for large key dimensions (d_k), dot products grow large in magnitude, pushing softmax into regions with vanishingly small gradients. Dividing by sqrt(d_k) keeps the variance of the dot products at approximately 1, maintaining effective gradient flow.

## How It Works

1. **Compute scores:** Multiply the query matrix Q by the transpose of the key matrix K, producing a matrix of raw attention scores.
2. **Scale:** Divide all scores by sqrt(d_k), where d_k is the dimension of the keys.
3. **Mask (optional):** In the decoder, apply a mask to prevent attending to future positions.
4. **Softmax:** Normalize scores across the key dimension to produce attention weights summing to 1.
5. **Weighted sum:** Multiply the attention weights by the value matrix V to produce the output.

## Key Properties

- **Efficient** — implemented as matrix multiplications, highly optimized on modern GPUs
- **Stable gradients** — the scaling factor prevents softmax saturation for large d_k
- **Linear in values** — output is a weighted combination of value vectors

## Applications

Scaled dot-product attention is the computational core of [[multi-head-attention]], which is in turn the building block of every layer in the [[transformer-architecture]].

## Related Concepts

- [[multi-head-attention]] — runs multiple scaled dot-product attention operations in parallel
- [[self-attention]] — uses scaled dot-product attention where Q, K, V come from the same sequence
- [[transformer-architecture]] — the architecture built on this attention formulation
- [[positional-encoding]] — provides position information to the inputs before attention

## Key Figures

- [[ashish-vaswani]] — co-author of the formulation in its Transformer context

## References

- [[attention-is-all-you-need]] — paper that introduced this specific formulation

## Notes

Modern implementations often use Flash Attention, which computes the exact same scaled dot-product attention but with a memory-efficient, tiling-based algorithm that avoids materializing the full attention matrix in GPU memory.
