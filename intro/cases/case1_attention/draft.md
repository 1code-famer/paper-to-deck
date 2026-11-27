# Attention Is All You Need — 引言与相关工作（草稿）

## 1 研究背景

- 序列建模的主流做法长期受限于顺序计算。
- 序列建模的主流做法长期受限于顺序计算。
- Jakob proposed replacing RNNs with self-attention and started the effort to evaluate this idea.
- Ashish, with Illia, designed and implemented the first Transformer models and has been crucially involved in every aspect of this work.
- †Work performed while at Google Brain.
- ‡Work performed while at Google Research.

## 2 相关工作

### 2.2 方法与技术路线

- Recurrent models typically factor computation along the symbol positions of the input and output sequences. [21][32]
### 2.4 其他相关工作

- Aligning the positions to steps in computation time, they generate a sequence of hidden states ht, as a function of the previous hidden state ht−1 and the input for position t. [21][32]
### 2.1 问题设定

- Attention mechanisms have become an integral part of compelling sequence modeling and transduction models in various tasks, allowing modeling of dependencies without regard to their distance in the input or output sequences [2, 19]. [27]
### 2.2 方法与技术路线

- In all but a few cases [27], however, such attention mechanisms are used in conjunction with a recurrent network.

## 3 研究空白

- 现有序列模型依赖循环结构，难以并行化，这一点在长序列上尤其明显。 [21][32]
- In all but a few cases [27], however, such attention mechanisms are used in conjunction with a recurrent network.
- To the best of our knowledge, however, the Transformer is the first transduction model relying entirely on self-attention to compute representations of its input and output without using sequencealigned RNNs or convolution. [9]

## 4 本文贡献

- In this work we propose the Transformer, a model architecture eschewing recurrence and instead relying entirely on an attention mechanism to draw global dependencies between input and output.
- In this work, we presented the Transformer, the first sequence transduction model based entirely on attention, replacing the recurrent layers most commonly used in encoder-decoder architectures with multi-headed self-attention.

