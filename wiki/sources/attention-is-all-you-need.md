---
title: "Attention Is All You Need"
type: source-summary
source_file: "sources/articles/attention-is-all-you-need.md"
source_type: article
author: "Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin"
source_date: "2017-06-12"
created: 2026-04-12
updated: 2026-04-12
tags: [deep-learning, natural-language-processing, transformer, attention, machine-translation]
---

# Attention Is All You Need

## Metadata

- **Authors:** Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin
- **Date:** June 12, 2017
- **Venue:** NeurIPS 2017
- **Affiliations:** [[google-brain]], [[google-research]], University of Toronto

## Summary

This landmark 2017 paper introduces the [[transformer-architecture]], a neural network design that replaces recurrence and convolution entirely with [[self-attention]] mechanisms. The authors demonstrate that a model built solely on attention can achieve state-of-the-art results on machine translation benchmarks while training significantly faster than recurrent alternatives.

The Transformer uses an encoder-decoder structure where both components are built from stacked layers of [[multi-head-attention]] and feed-forward networks. The architecture's key innovation is that it processes all positions in a sequence simultaneously rather than sequentially, enabling massive parallelization during training.

The paper established new state-of-the-art BLEU scores on WMT 2014 English-to-German (28.4) and English-to-French (41.8) translation tasks, training in just 3.5 days on eight GPUs — a fraction of the cost of competing approaches.

## Key Arguments

1. **Recurrence is a bottleneck.** Sequential computation in RNNs prevents parallelization and creates difficulty modeling long-range dependencies. Self-attention connects all positions with a constant number of operations.

2. **Attention alone suffices.** The Transformer demonstrates that neither recurrence nor convolution is necessary for high-quality sequence transduction. Attention mechanisms can capture all necessary dependencies.

3. **Scaling through parallelism.** By removing sequential dependencies, the Transformer enables far more efficient use of modern GPU hardware, dramatically reducing training time and cost.

## Notable Quotes

> "We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely."

> "Multi-head attention allows the model to jointly attend to information from different representation subspaces at different positions."

## Entities Mentioned

- [[google-brain]] — primary research affiliation of the authors
- [[google-research]] — co-affiliation of several authors
- [[ashish-vaswani]] — first author of the paper

## Concepts Covered

- [[transformer-architecture]] — the central contribution of the paper
- [[self-attention]] — the core mechanism replacing recurrence
- [[multi-head-attention]] — parallel attention across subspaces
- [[positional-encoding]] — sinusoidal scheme to inject position information
- [[scaled-dot-product-attention]] — the specific attention formulation used

## Takeaways

The Transformer is arguably the most consequential deep learning architecture paper of the 2010s. It directly enabled BERT, GPT, T5, Vision Transformers, and the entire large language model revolution. Its core insight — that attention mechanisms alone can model sequence dependencies — fundamentally shifted the field away from recurrent architectures and toward the scaling paradigm that defines modern AI.

## Notes

The paper focuses on machine translation, but its impact extended far beyond NLP into computer vision, speech, biology, and other domains. The title itself became iconic shorthand for the paradigm shift from recurrence to attention.
