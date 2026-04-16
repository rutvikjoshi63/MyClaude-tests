# Attention Is All You Need

**Authors:** Ashish Vaswani, Noam Shazeer, Niki Parmar, Jakob Uszkoreit, Llion Jones, Aidan N. Gomez, Łukasz Kaiser, Illia Polosukhin
**Published:** June 12, 2017
**Venue:** NeurIPS 2017
**Affiliation:** Google Brain, Google Research, University of Toronto

## Abstract

The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include an encoder and a decoder. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely. Experiments on two machine translation tasks show these models to be superior in quality while being more parallelizable and requiring significantly less time to train. Our model achieves 28.4 BLEU on the WMT 2014 English-to-German translation task, improving over the existing best results, including ensembles, by over 2 BLEU. On the WMT 2014 English-to-French translation task, our model establishes a new single-model state-of-the-art BLEU score of 41.8 after training for 3.5 days on eight GPUs, a small fraction of the training costs of the best models from the literature.

## Key Contributions

### 1. The Transformer Architecture

The paper introduces the Transformer, a model architecture that eschews recurrence entirely and instead relies on an attention mechanism to draw global dependencies between input and output. The Transformer follows an encoder-decoder structure using stacked self-attention and point-wise, fully connected layers for both the encoder and decoder.

The encoder maps an input sequence of symbol representations to a sequence of continuous representations. Given these continuous representations, the decoder then generates an output sequence of symbols one element at a time. At each step the model is auto-regressive, consuming the previously generated symbols as additional input when generating the next.

### 2. Scaled Dot-Product Attention

The attention function maps a query and a set of key-value pairs to an output. The output is computed as a weighted sum of the values, where the weight assigned to each value is computed by a compatibility function of the query with the corresponding key.

The authors call their particular attention "Scaled Dot-Product Attention." The input consists of queries and keys of dimension d_k, and values of dimension d_v. The dot products of the query with all keys are computed, divided by sqrt(d_k), and a softmax function is applied to obtain the weights on the values.

The scaling factor of 1/sqrt(d_k) is critical. For large values of d_k, the dot products grow large in magnitude, pushing the softmax function into regions where it has extremely small gradients. The scaling counteracts this effect.

### 3. Multi-Head Attention

Instead of performing a single attention function with d_model-dimensional keys, values, and queries, the authors found it beneficial to linearly project the queries, keys, and values h times with different, learned linear projections. On each of these projected versions, the attention function is performed in parallel, yielding d_v-dimensional output values. These are concatenated and once again projected, resulting in the final values.

Multi-head attention allows the model to jointly attend to information from different representation subspaces at different positions. With a single attention head, averaging inhibits this.

The paper uses h=8 parallel attention heads with d_k = d_v = d_model/h = 64.

### 4. Positional Encoding

Since the model contains no recurrence and no convolution, positional encodings are added to the input embeddings to give the model information about the relative or absolute position of tokens in the sequence. The authors use sine and cosine functions of different frequencies for this purpose.

The positional encoding has the same dimension d_model as the embeddings, so they can be summed. The authors chose sinusoidal functions because they hypothesized that it would allow the model to easily learn to attend by relative positions, since for any fixed offset k, PE(pos+k) can be represented as a linear function of PE(pos).

### 5. Training Details

- **Optimizer:** Adam with β1=0.9, β2=0.98, ε=10^−9
- **Learning rate schedule:** Linear warmup for 4000 steps, then decrease proportionally to the inverse square root of the step number
- **Regularization:** Residual dropout (P_drop=0.1) and label smoothing (ε_ls=0.1)
- **Hardware:** 8 NVIDIA P100 GPUs
- **Training time:** 3.5 days for the base model, 12 hours for smaller models

## Results

| Task | BLEU Score | Previous SOTA |
|------|-----------|---------------|
| EN-DE (WMT 2014) | 28.4 | 26.36 |
| EN-FR (WMT 2014) | 41.8 | 41.0 |

The Transformer outperformed all previously published models and ensembles on both tasks while requiring a fraction of the training cost.

## Impact

The Transformer architecture has become the foundation for virtually all modern large language models, including BERT, GPT, T5, and their successors. The self-attention mechanism enables massive parallelization during training, which combined with the scaling properties of the architecture, has driven the era of large-scale pre-trained models.

Key subsequent developments built on this work:
- **BERT** (Devlin et al., 2018) — bidirectional encoder representations using only the encoder stack
- **GPT** (Radford et al., 2018) — autoregressive language model using only the decoder stack
- **T5** (Raffel et al., 2019) — text-to-text framework using the full encoder-decoder
- **Vision Transformer (ViT)** — extending self-attention to image patches

The paper's title, "Attention Is All You Need," became one of the most cited phrases in modern AI research, encapsulating the insight that attention mechanisms alone — without recurrence or convolution — are sufficient for state-of-the-art sequence modeling.
