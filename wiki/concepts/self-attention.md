---
title: "Self-Attention"
type: concept
domain: "deep learning"
created: 2026-04-12
updated: 2026-04-12
tags: [deep-learning, attention, neural-networks, natural-language-processing]
aliases: [intra-attention]
---

# Self-Attention

## Definition

Self-attention (also called intra-attention) is a mechanism where each element in a sequence computes attention weights over all other elements in the same sequence. This allows every position to directly incorporate information from every other position, capturing dependencies regardless of distance.

## Background

Attention mechanisms were originally developed for sequence-to-sequence models, where a decoder attends to encoder outputs. Self-attention extends this idea by having a sequence attend to itself. The concept became central to deep learning through the [[transformer-architecture]], introduced in "[[attention-is-all-you-need|Attention Is All You Need]]" (2017), where self-attention replaced recurrence as the primary mechanism for sequence modeling.

## How It Works

Given an input sequence, self-attention operates in three steps:

1. Each input position is projected into three vectors: a **query**, a **key**, and a **value**.
2. For each position, the query is compared (via dot product) against all keys to produce attention scores.
3. Scores are normalized via softmax and used to compute a weighted sum of values, producing the output for that position.

In the [[transformer-architecture]], this is implemented as [[scaled-dot-product-attention]] and extended to [[multi-head-attention]] for richer representations.

## Key Properties

- **Global receptive field** — every position can attend to every other position in O(1) layers
- **Permutation equivariant** — output is independent of input order (requires [[positional-encoding]] to capture sequence structure)
- **Parallelizable** — all positions compute attention simultaneously
- **Quadratic complexity** — O(n^2) in sequence length for both time and memory, which limits very long sequences

## Applications

Self-attention is the core computational primitive in:
- Large language models (GPT, BERT, T5, PaLM)
- Vision Transformers (ViT)
- Protein structure prediction (AlphaFold)
- Speech recognition and synthesis

## Related Concepts

- [[transformer-architecture]] — the architecture built entirely on self-attention
- [[multi-head-attention]] — self-attention applied across multiple parallel subspaces
- [[scaled-dot-product-attention]] — the specific dot-product formulation
- [[positional-encoding]] — necessary to inject position information since self-attention is permutation equivariant

## Key Figures

- [[ashish-vaswani]] — first author of the paper that made self-attention the dominant sequence modeling mechanism

## References

- [[attention-is-all-you-need]] — the paper demonstrating self-attention as a complete replacement for recurrence

## Notes

The quadratic cost of self-attention in sequence length has motivated substantial research into efficient attention variants (sparse attention, linear attention, flash attention), though standard self-attention remains dominant in practice for typical sequence lengths.
