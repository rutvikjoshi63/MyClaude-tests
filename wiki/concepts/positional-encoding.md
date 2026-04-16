---
title: "Positional Encoding"
type: concept
domain: "deep learning"
created: 2026-04-12
updated: 2026-04-12
tags: [deep-learning, transformer, sequence-modeling]
aliases: [positional embeddings, position encoding]
---

# Positional Encoding

## Definition

Positional encoding is a technique for injecting sequence order information into models that have no inherent notion of position. In the [[transformer-architecture]], sinusoidal functions of varying frequencies are added to input embeddings so the model can distinguish between tokens at different positions.

## Background

Because [[self-attention]] is permutation equivariant — it produces the same output regardless of input order — the [[transformer-architecture]] requires an explicit signal to encode position. The original "[[attention-is-all-you-need|Attention Is All You Need]]" paper introduced sinusoidal positional encodings, though learned positional embeddings were also tested and found to produce nearly identical results.

## How It Works

For each position `pos` and each dimension `i` of the embedding:

- Even dimensions use: `PE(pos, 2i) = sin(pos / 10000^(2i/d_model))`
- Odd dimensions use: `PE(pos, 2i+1) = cos(pos / 10000^(2i/d_model))`

These encodings have the same dimensionality as the token embeddings and are added element-wise. The sinusoidal formulation was chosen because for any fixed offset k, `PE(pos+k)` can be expressed as a linear function of `PE(pos)`, potentially helping the model learn relative position relationships.

## Key Properties

- **Deterministic** — no learned parameters required (in the sinusoidal variant)
- **Generalizable** — can theoretically extend to sequence lengths not seen during training
- **Linear relative encoding** — fixed offsets correspond to linear transformations in the encoding space

## Applications

Positional encoding or its variants appear in all Transformer-based models. Major variations include:
- **Learned positional embeddings** — used in BERT, GPT
- **Rotary Position Embeddings (RoPE)** — used in Llama, PaLM
- **ALiBi** — attention with linear biases, used in BLOOM

## Related Concepts

- [[transformer-architecture]] — the architecture requiring positional encoding
- [[self-attention]] — the mechanism that is position-agnostic without encoding
- [[multi-head-attention]] — receives position-encoded inputs
- [[scaled-dot-product-attention]] — operates on position-encoded representations

## Key Figures

- [[ashish-vaswani]] — co-author of the original sinusoidal positional encoding scheme

## References

- [[attention-is-all-you-need]] — introduced the sinusoidal positional encoding scheme

## Notes

The original sinusoidal scheme has been largely supplanted by learned embeddings and relative position methods in modern models, though the core insight — that Transformers need explicit position information — remains fundamental.
