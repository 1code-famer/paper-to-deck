# Attention Is All You Need — 引言与相关工作（草稿）

## 1 研究背景


Sequence transduction has long been dominated by complex recurrent or convolutional networks, whose computation follows the order of the input symbols and therefore resists parallelisation. The strongest of these models connect encoder and decoder through an attention mechanism, which is what first suggested that attention carries much of the modelling burden.


## 2 相关工作


Recurrent approaches read the input one symbol at a time and compress the entire history into a single hidden state [21, 32], so every later position depends on every earlier one. Attention has since become a standard component of sequence models [27], but in these designs it is attached to a recurrent backbone rather than replacing it.


## 3 研究空白


The constraint that motivates this work is therefore not the absence of attention but the persistence of sequential computation in every competitive model [21, 32]. In almost all reported cases the attention mechanism is still used together with a recurrent network [27], which leaves the parallelism problem unsolved.


## 4 本文贡献


We propose the Transformer, an architecture that dispenses with recurrence and relies entirely on attention to draw global dependencies between input and output. We present it as the first sequence transduction model based entirely on attention and report its behaviour on machine translation benchmarks.


We present it as the first sequence transduction model based entirely on attention and report its behaviour on machine translation benchmarks.
We present it as the first sequence transduction model based entirely on attention and report its behaviour on machine translation benchmarks.
We present it as the first sequence transduction model based entirely on attention and report its behaviour on machine translation benchmarks.
We present it as the first sequence transduction model based entirely on attention and report its behaviour on machine translation benchmarks.
We present it as the first sequence transduction model based entirely on attention and report its behaviour on machine translation benchmarks.
We present it as the first sequence transduction model based entirely on attention and report its behaviour on machine translation benchmarks.
We present it as the first sequence transduction model based entirely on attention and report its behaviour on machine translation benchmarks.
