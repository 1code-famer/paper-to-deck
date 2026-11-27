# Attention Is All You Need

*Ashish Vaswani∗ · Noam Shazeer∗*

来源：D:\ppt-work\testdata\attention.pdf · 共 15 页 · 解析后端 pymupdf · 锚点格式 `pNN-bNNN`

## 论文卡片

| 字段 | 内容 | 原文定位 |
|---|---|---|
| 研究问题 | We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely. On th | p.1 [p01-b017]、p.1 [p01-b017] |
| 研究数据 | An attention function can be described as mapping a query and a set of key-value pairs to an output, where the query, keys, values, and output are all vectors.  | p.3 [p03-b007]、p.4 [p04-b012] |
| 方法条件 | The Transformer follows this overall architecture using stacked self-attention and point-wise, fully connected layers for both the encoder and decoder, shown in | p.3 [p03-b002]、p.5 [p05-b012] |
| 主要发现 | On the WMT 2014 English-to-French translation task, our big model achieves a BLEU score of 41.0, outperforming all of the previously published single models, at | p.8 [p08-b017]、p.8 [p08-b016] |
| 局限与前提 | In this work, we presented the Transformer, the first sequence transduction model based entirely on attention, replacing the recurrent layers most commonly used | p.10 [p10-b006]、p.10 [p10-b007] |

## 章节笔记

### Abstract  ·  p.1
- The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include an encoder and a decoder.  
  `p.1 [p01-b017]`
- The best performing models also connect the encoder and decoder through an attention mechanism.  
  `p.1 [p01-b017]`
- We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely.  
  `p.1 [p01-b017]`

### 1 Introduction  ·  p.2
- Recurrent neural networks, long short-term memory [13] and gated recurrent [7] neural networks in particular, have been firmly established as state of the art approaches in sequence modeling and transduction problems suc  
  `p.2 [p02-b002]`
- Numerous efforts have since continued to push the boundaries of recurrent language models and encoder-decoder architectures [38, 24, 15].  
  `p.2 [p02-b002]`
- Recurrent models typically factor computation along the symbol positions of the input and output sequences.  
  `p.2 [p02-b003]`

### 2 Background  ·  p.2
- The goal of reducing sequential computation also forms the foundation of the Extended Neural GPU [16], ByteNet [18] and ConvS2S [9], all of which use convolutional neural networks as basic building block, computing hidde  
  `p.2 [p02-b007]`
- In these models, the number of operations required to relate signals from two arbitrary input or output positions grows in the distance between positions, linearly for ConvS2S and logarithmically for ByteNet.  
  `p.2 [p02-b007]`
- This makes it more difficult to learn dependencies between distant positions [12].  
  `p.2 [p02-b007]`

### 3 Model Architecture  ·  p.2
- Most competitive neural sequence transduction models have an encoder-decoder structure [5, 2, 35].  
  `p.2 [p02-b012]`
- Here, the encoder maps an input sequence of symbol representations (x1, ..., xn) to a sequence of continuous representations z = (z1, ..., zn).  
  `p.2 [p02-b012]`
- Given z, the decoder then generates an output sequence (y1, ..., ym) of symbols one element at a time.  
  `p.2 [p02-b012]`

### 3.1 Encoder and Decoder Stacks  ·  p.3
- Encoder: The encoder is composed of a stack of N = 6 identical layers.  
  `p.3 [p03-b004]`
- Each layer has two sub-layers.  
  `p.3 [p03-b004]`
- The first is a multi-head self-attention mechanism, and the second is a simple, position- wise fully connected feed-forward network.  
  `p.3 [p03-b004]`

### 3.2 Attention  ·  p.3
- An attention function can be described as mapping a query and a set of key-value pairs to an output, where the query, keys, values, and output are all vectors.  
  `p.3 [p03-b007]`
- The output is computed as a weighted sum  
  `p.3 [p03-b007]`
- of the values, where the weight assigned to each value is computed by a compatibility function of the query with the corresponding key.  
  `p.4 [p04-b004]`

### 3.2.1 Scaled Dot-Product Attention  ·  p.4
- We call our particular attention "Scaled Dot-Product Attention" (Figure 2).  
  `p.4 [p04-b006]`
- The input consists of queries and keys of dimension dk, and values of dimension dv.  
  `p.4 [p04-b006]`
- We compute the dot products of the query with all keys, divide each by √dk, and apply a softmax function to obtain the weights on the values.  
  `p.4 [p04-b006]`

### 3.2.2 Multi-Head Attention  ·  p.4
- Instead of performing a single attention function with dmodel-dimensional keys, values and queries, we found it beneficial to linearly project the queries, keys and values h times with different, learned linear projectio  
  `p.4 [p04-b014]`
- On each of these projected versions of queries, keys and values we then perform the attention function in parallel, yielding dv-dimensional  
  `p.4 [p04-b014]`
- 4To illustrate why the dot products get large, assume that the components of q and k are independent random variables with mean 0 and variance 1.  
  `p.4 [p04-b015]`

### 3.2.3 Applications of Attention in our Model  ·  p.5
- The Transformer uses multi-head attention in three different ways:  
  `p.5 [p05-b014]`
- • In "encoder-decoder attention" layers, the queries come from the previous decoder layer, and the memory keys and values come from the output of the encoder.  
  `p.5 [p05-b015]`
- This allows every position in the decoder to attend over all positions in the input sequence.  
  `p.5 [p05-b015]`

### 3.3 Position-wise Feed-Forward Networks  ·  p.5
- In addition to attention sub-layers, each of the layers in our encoder and decoder contains a fully connected feed-forward network, which is applied to each position separately and identically.  
  `p.5 [p05-b019]`
- This consists of two linear transformations with a ReLU activation in between.  
  `p.5 [p05-b019]`
- FFN(x) = max(0, xW1 + b1)W2 + b2 (2)  
  `p.5 [p05-b020]`

### 3.4 Embeddings and Softmax  ·  p.5
- Similarly to other sequence transduction models, we use learned embeddings to convert the input tokens and output tokens to vectors of dimension dmodel.  
  `p.5 [p05-b023]`
- We also use the usual learned linear transfor- mation and softmax function to convert the decoder output to predicted next-token probabilities.  
  `p.5 [p05-b023]`
- In our model, we share the same weight matrix between the two embedding layers and the pre-softmax linear transformation, similar to [30].  
  `p.5 [p05-b023]`

### 3.5 Positional Encoding  ·  p.6
- Since our model contains no recurrence and no convolution, in order for the model to make use of the order of the sequence, we must inject some information about the relative or absolute position of the tokens in the seq  
  `p.6 [p06-b003]`
- To this end, we add "positional encodings" to the input embeddings at the bottoms of the encoder and decoder stacks.  
  `p.6 [p06-b003]`
- The positional encodings have the same dimension dmodel as the embeddings, so that the two can be summed.  
  `p.6 [p06-b003]`

### 4 Why Self-Attention  ·  p.6
- In this section we compare various aspects of self-attention layers to the recurrent and convolu- tional layers commonly used for mapping one variable-length sequence of symbol representations (x1, ..., xn) to another se  
  `p.6 [p06-b008]`
- layer in a typical sequence transduction encoder or decoder.  
  `p.6 [p06-b009]`
- Motivating our use of self-attention we consider three desiderata.  
  `p.6 [p06-b009]`

### 5 Training  ·  p.7
- This section describes the training regime for our models.  
  `p.7 [p07-b005]`

### 5.1 Training Data and Batching  ·  p.7
- We trained on the standard WMT 2014 English-German dataset consisting of about 4.5 million sentence pairs.  
  `p.7 [p07-b007]`
- Sentences were encoded using byte-pair encoding [3], which has a shared source- target vocabulary of about 37000 tokens.  
  `p.7 [p07-b007]`
- For English-French, we used the significantly larger WMT 2014 English-French dataset consisting of 36M sentences and split tokens into a 32000 word-piece vocabulary [38].  
  `p.7 [p07-b007]`

### 5.2 Hardware and Schedule  ·  p.7
- We trained our models on one machine with 8 NVIDIA P100 GPUs.  
  `p.7 [p07-b009]`
- For our base models using the hyperparameters described throughout the paper, each training step took about 0.4 seconds.  
  `p.7 [p07-b009]`
- We trained the base models for a total of 100,000 steps or 12 hours.  
  `p.7 [p07-b009]`

### 5.3 Optimizer  ·  p.7
- We used the Adam optimizer [20] with β1 = 0.9, β2 = 0.98 and ϵ = 10−9.  
  `p.7 [p07-b011]`
- We varied the learning rate over the course of training, according to the formula:  
  `p.7 [p07-b011]`
- model · min(step_num−0.5, step_num · warmup_steps−1.5) (3)  
  `p.7 [p07-b013]`

### 5.4 Regularization  ·  p.7
- We employ three types of regularization during training:  
  `p.7 [p07-b016]`
- EN-DE EN-FR EN-DE EN-FR ByteNet [18] 23.75 Deep-Att + PosUnk [39] 39.2 1.0 · 1020  
  `p.8 [p08-b003]`
- GNMT + RL [38] 24.6 39.92 2.3 · 1019 1.4 · 1020  
  `p.8 [p08-b004]`

### 6 Results  ·  p.8
> 该章节没有可引用的正文（可能只有标题，或段落字间空格丢失）

### 6.1 Machine Translation  ·  p.8
- On the WMT 2014 English-to-German translation task, the big transformer model (Transformer (big) in Table 2) outperforms the best previously reported models (including ensembles) by more than 2.0 BLEU, establishing a new  
  `p.8 [p08-b016]`
- The configuration of this model is listed in the bottom line of Table 3.  
  `p.8 [p08-b016]`
- Training took 3.5 days on 8 P100 GPUs.  
  `p.8 [p08-b016]`

### 6.2 Model Variations  ·  p.8
- To evaluate the importance of different components of the Transformer, we varied our base model in different ways, measuring the change in performance on English-to-German translation on the  
  `p.8 [p08-b021]`
- base 6 512 2048 8 64 64 0.1 0.1 100K 4.92 25.8 65  
  `p.9 [p09-b002]`
- (B) 16 5.16 25.1 58 32 5.01 25.4 60  
  `p.9 [p09-b004]`

### 6.3 English Constituency Parsing  ·  p.9
- To evaluate if the Transformer can generalize to other tasks we performed experiments on English constituency parsing.  
  `p.9 [p09-b012]`
- This task presents specific challenges: the output is subject to strong structural constraints and is significantly longer than the input.  
  `p.9 [p09-b012]`
- Furthermore, RNN sequence-to-sequence models have not been able to attain state-of-the-art results in small-data regimes [37].  
  `p.9 [p09-b012]`

### 7 Conclusion  ·  p.10
- In this work, we presented the Transformer, the first sequence transduction model based entirely on attention, replacing the recurrent layers most commonly used in encoder-decoder architectures with multi-headed self-att  
  `p.10 [p10-b006]`
- For translation tasks, the Transformer can be trained significantly faster than architectures based on recurrent or convolutional layers.  
  `p.10 [p10-b007]`
- On both WMT 2014 English-to-German and WMT 2014 English-to-French translation tasks, we achieve a new state of the art.  
  `p.10 [p10-b007]`

## 知识点

| id | 类型 | 条目 | 说明 | 定位 |
|---|---|---|---|---|
| K001 | metric | 28.4 BLEU | less time to train. Our model achieves 28.4 BLEU on the WMT 2014 English- to-Ger | p.1 [p01-b017] |
| K002 | metric | 2 BLEU | t results, including ensembles, by over 2 BLEU. On the WMT 2014 English-to-Frenc | p.1 [p01-b017] |
| K003 | metric | 3.5 days | t BLEU score of 41.8 after training for 3.5 days on eight GPUs, a small fraction | p.1 [p01-b017] |
| K004 | metric | 3.5 days | models were trained for 300,000 steps (3.5 days). | p.7 [p07-b009] |
| K005 | metric | 2.0 BLEU | dels (including ensembles) by more than 2.0 BLEU, establishing a new state-of-th | p.8 [p08-b016] |
| K006 | metric | 3.5 days | e bottom line of Table 3. Training took 3.5 days on 8 P100 GPUs. Even our base m | p.8 [p08-b016] |
| K007 | metric | 0.9 BLEU | n 3.2.2. While single-head attention is 0.9 BLEU worse than the best setting, qu | p.9 [p09-b009] |
| K008 | metric | 23 F1 | Parser Training WSJ 23 F1 Vinyals & Kaiser el al. (2014) [37] WSJ | p.10 [p10-b020] |
| K009 | formula | 公式 (1) | )V (1) | p.4 [p04-b010] |
| K010 | formula | 公式 (2) | FFN(x) = max(0, xW1 + b1)W2 + b2 (2) | p.5 [p05-b020] |
| K011 | formula | 公式 (3) | model · min(step_num−0.5, step_num · warmup_steps−1.5) (3) | p.7 [p07-b013] |
| K012 | figure | Figure 1 | The Transformer - model architecture. | p.3 [p03-b001] |
| K013 | figure | Figure 2 | (left) Scaled Dot-Product Attention. (right) Multi-Head Attention consists of se | p.4 [p04-b003] |
| K014 | figure | Figure 3 | An example of the attention mechanism following long-distance dependencies in th | p.13 [p13-b068] |
| K015 | figure | Figure 4 | Two attention heads, also in layer 5 of 6, apparently involved in anaphora resol | p.14 [p14-b109] |
| K016 | figure | Figure 5 | Many of the attention heads exhibit behaviour that seems related to the structur | p.15 [p15-b109] |
| K017 | table | Table 1 | Maximum path lengths, per-layer complexity and minimum number of sequential oper | p.6 [p06-b001] |
| K018 | table | Table 2 | The Transformer achieves better BLEU scores than previous state-of-the-art model | p.8 [p08-b001] |
| K019 | table | Table 3 | Variations on the Transformer architecture. Unlisted values are identical to tho | p.9 [p09-b001] |
| K020 | table | Table 4 | The Transformer generalizes well to English constituency parsing (Results are on | p.10 [p10-b001] |
| K021 | term | Transformer | 在论文中出现 17 次 | p.1 [p01-b017] |
| K022 | term | Table | 在论文中出现 8 次 | p.6 [p06-b006] |
| K023 | term | Yoshua Bengio | 在论文中出现 5 次 | p.10 [p10-b014] |
| K024 | term | Neural | 在论文中出现 5 次 | p.10 [p10-b014] |
| K025 | term | Kaiser | 在论文中出现 5 次 | p.10 [p10-b020] |
| K026 | term | Google Research | 在论文中出现 4 次 | p.1 [p01-b008] |
| K027 | term | English-to-French | 在论文中出现 4 次 | p.1 [p01-b017] |
| K028 | term | Neural Information Processing Systems | 在论文中出现 4 次 | p.1 [p01-b020] |
| K029 | term | Recurrent | 在论文中出现 4 次 | p.2 [p02-b002] |
| K030 | term | the Transformer | 在论文中出现 4 次 | p.2 [p02-b005] |
| K031 | term | While | 在论文中出现 4 次 | p.4 [p04-b011] |
| K032 | term | English-to-German | 在论文中出现 4 次 | p.8 [p08-b016] |
| K033 | term | Proceedings | 在论文中出现 4 次 | p.11 [p11-b013] |
| K034 | term | Advances | 在论文中出现 4 次 | p.11 [p11-b022] |
| K035 | term | Ilya Sutskever | 在论文中出现 4 次 | p.11 [p11-b024] |
| K036 | term | English | 在论文中出现 3 次 | p.1 [p01-b017] |
| K037 | term | ByteNet | 在论文中出现 3 次 | p.2 [p02-b007] |
| K038 | term | Self-attention | 在论文中出现 3 次 | p.2 [p02-b008] |
| K039 | term | Figure | 在论文中出现 3 次 | p.3 [p03-b002] |
| K040 | term | Learning | 在论文中出现 3 次 | p.6 [p06-b011] |
| K041 | term | Pdrop | 在论文中出现 3 次 | p.8 [p08-b012] |
| K042 | term | Hinton | 在论文中出现 3 次 | p.10 [p10-b012] |
| K043 | term | Kyunghyun Cho | 在论文中出现 3 次 | p.10 [p10-b014] |
| K044 | term | Minh-Thang Luong | 在论文中出现 3 次 | p.10 [p10-b016] |
| K045 | term | Vinyals | 在论文中出现 3 次 | p.10 [p10-b020] |
| K046 | term | Oriol Vinyals | 在论文中出现 3 次 | p.11 [p11-b020] |
| K047 | term | International Conference | 在论文中出现 3 次 | p.11 [p11-b024] |
| K048 | term | Aidan | 在论文中出现 2 次 | p.1 [p01-b009] |
| K049 | term | Jakob Uszkoreit | 在论文中出现 2 次 | p.1 [p01-b012] |
| K050 | term | Conference | 在论文中出现 2 次 | p.1 [p01-b020] |
| K051 | term | End-to-end | 在论文中出现 2 次 | p.2 [p02-b009] |
| K052 | term | Sublayer | 在论文中出现 2 次 | p.3 [p03-b004] |
| K053 | term | Similarly | 在论文中出现 2 次 | p.5 [p05-b017] |
| K054 | term | Another | 在论文中出现 2 次 | p.5 [p05-b021] |
| K055 | term | PEpos | 在论文中出现 2 次 | p.6 [p06-b005] |
| K056 | term | Convolutional | 在论文中出现 2 次 | p.6 [p06-b013] |
| K057 | term | Deep-Att | 在论文中出现 2 次 | p.8 [p08-b003] |
| K058 | term | Ensemble | 在论文中出现 2 次 | p.8 [p08-b008] |
| K059 | term | Section | 在论文中出现 2 次 | p.9 [p09-b009] |
| K060 | term | Nal Kalchbrenner | 在论文中出现 2 次 | p.10 [p10-b010] |

## 不确定与未报告
- 以下章节没有可引用正文，已如实留空：6 Results
- 374 个文本块因 PDF 字间空格丢失未被引用（仅保留锚点）
