---
title: "Transformer Architecture"
type: concept
domain: "deep learning"
created: 2026-04-12
updated: 2026-04-12
tags: [deep-learning, neural-networks, natural-language-processing, attention, architecture]
aliases: [transformer, transformers]
---

# Transformer Architecture

## Definition

The Transformer is a neural network architecture introduced in 2017 that processes sequences using [[self-attention]] mechanisms instead of recurrence or convolution. It uses an encoder-decoder structure built from stacked layers of [[multi-head-attention]] and feed-forward networks, enabling parallel processing of all positions in a sequence simultaneously.

## Background

Before the Transformer, sequence-to-sequence models relied on recurrent neural networks (RNNs, LSTMs, GRUs) that processed tokens one at a time. This sequential bottleneck limited parallelization and made it difficult to model long-range dependencies. Attention mechanisms had been used to augment RNNs, but the Transformer was the first architecture to use attention as the sole computational mechanism.

The architecture was introduced by [[ashish-vaswani]] and colleagues at [[google-brain]] and [[google-research]] in the paper "[[attention-is-all-you-need|Attention Is All You Need]]" (NeurIPS 2017).

## How It Works

The Transformer consists of:

1. **Encoder stack** — processes the input sequence into continuous representations. Each layer contains a [[multi-head-attention]] sublayer and a feed-forward sublayer, both with residual connections and layer normalization.

2. **Decoder stack** — generates the output sequence autoregressively. Each layer adds a masked self-attention sublayer (preventing attention to future positions) plus a cross-attention sublayer that attends to the encoder output.

3. **[[positional-encoding]]** — sinusoidal functions injected into input embeddings to provide position information, since the architecture has no inherent notion of sequence order.

4. **[[scaled-dot-product-attention]]** — the core operation: queries, keys, and values are combined via dot products, scaled by 1/sqrt(d_k), and passed through softmax to produce weighted outputs.

## Key Properties

- **Parallelizable** — all positions are processed simultaneously, enabling efficient GPU utilization
- **Constant path length** — self-attention connects any two positions in O(1) operations, versus O(n) for RNNs
- **Scalable** — performance improves predictably with model size and data
- **Modular** — encoder-only, decoder-only, and encoder-decoder variants are all effective

## Applications

The Transformer has been applied to virtually every domain of machine learning:

- **NLP:** machine translation, text generation, summarization, question answering
- **Computer vision:** image classification (ViT), object detection, image generation
- **Speech:** speech recognition, text-to-speech
- **Biology:** protein structure prediction (AlphaFold)
- **Multimodal:** vision-language models, audio-text models

## Related Concepts

- [[self-attention]] — the core mechanism that replaces recurrence
- [[multi-head-attention]] — parallel attention across representation subspaces
- [[positional-encoding]] — position information injection scheme
- [[scaled-dot-product-attention]] — the specific attention computation

## Key Figures

- [[ashish-vaswani]] — first author of the original paper
- [[google-brain]] — primary research organization behind the paper

## References

- [[attention-is-all-you-need]] — the foundational paper introducing this architecture

## Notes

The Transformer's success led to a fundamental shift in AI research methodology: from designing task-specific architectures to scaling a single general architecture with more data and parameters. This scaling paradigm produced GPT, BERT, T5, PaLM, and the entire large language model ecosystem.
