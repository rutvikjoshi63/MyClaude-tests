---
title: "Multi-Head Attention"
type: concept
domain: "deep learning"
created: 2026-04-12
updated: 2026-04-12
tags: [deep-learning, attention, transformer, neural-networks]
aliases: [MHA]
---

# Multi-Head Attention

## Definition

Multi-head attention is a mechanism that runs multiple [[self-attention]] operations in parallel, each with different learned linear projections. The outputs from all attention "heads" are concatenated and projected to produce the final result. This allows the model to attend to information from different representation subspaces at different positions simultaneously.

## Background

Multi-head attention was introduced as part of the [[transformer-architecture]] in "[[attention-is-all-you-need|Attention Is All You Need]]" (2017). The authors found that a single attention function with full dimensionality was less effective than splitting the representation into multiple lower-dimensional heads. The original paper used h=8 heads with d_k = d_v = 64 (where d_model = 512).

## How It Works

1. The input queries, keys, and values are each linearly projected h times into d_k, d_k, and d_v dimensions respectively.
2. [[scaled-dot-product-attention]] is applied to each of the h projected sets in parallel.
3. The h output vectors are concatenated into a single vector.
4. A final linear projection produces the output.

Each head can learn to focus on different types of relationships (e.g., syntactic dependencies in one head, semantic similarity in another).

## Key Properties

- **Diverse representations** — different heads capture different types of relationships
- **Same computational cost** — total computation is similar to single-head attention with full dimensionality, since each head operates on a reduced dimension
- **Interpretable** — individual heads can sometimes be mapped to linguistically meaningful attention patterns

## Applications

Multi-head attention is used in every layer of the [[transformer-architecture]] and all its derivatives, including encoder self-attention, decoder self-attention, and encoder-decoder cross-attention.

## Related Concepts

- [[self-attention]] — the single-head operation that multi-head attention parallelizes
- [[scaled-dot-product-attention]] — the computation within each head
- [[transformer-architecture]] — the architecture that introduced multi-head attention
- [[positional-encoding]] — provides position information to the attention mechanism

## Key Figures

- [[ashish-vaswani]] — co-inventor as part of the Transformer paper

## References

- [[attention-is-all-you-need]] — original paper introducing multi-head attention

## Notes

Subsequent research has explored variations including multi-query attention (shared keys/values across heads for inference efficiency) and grouped-query attention, used in models like Llama 2.
