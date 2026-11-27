# 断言清单：Attention Is All You Need

来源：D:\ppt-work\testdata\attention.pdf · 15 页 · 作者 Ashish Vaswani∗ · Noam Shazeer∗ · 年份 2023

共 48 条断言，36 条被规则拒绝。

- **A001** `the big transformer model (Transformer (big) in Table 2)` —outperforms→ `2.0 BLEU`  
  p.8 `[p08-b016]` · On the WMT 2014 English-to-German translation task, the big transformer model (Transformer (big) in Table 2) outperforms the best previously reported 
- **A002** `Our model` —achieves→ `28.4 BLEU`  
  p.1 `[p01-b017]` · Our model achieves 28.4 BLEU on the WMT 2014 Englishto-German translation task, improving over the existing best results, including ensembles, by over
- **A003** `the best models from the literature` —reports→ `3.5 days`  
  p.1 `[p01-b017]` · On the WMT 2014 English-to-French translation task, our model establishes a new single-model state-of-the-art BLEU score of 41.8 after training for 3.
- **A004** `Self-attention has been` —uses→ `Self-attention has been used successfully in a variety of tasks including reading comprehension, abstractive summarizati `  
  p.2 `[p02-b008]` · Self-attention has been used successfully in a variety of tasks including reading comprehension, abstractive summarization, textual entailment and lea
- **A005** `End-to-end memory networks are` —uses→ `End-to-end memory networks are based on a recurrent attention mechanism instead of sequencealigned recurrence and have b `  
  p.2 `[p02-b009]` · End-to-end memory networks are based on a recurrent attention mechanism instead of sequencealigned recurrence and have been shown to perform well on s
- **A006** `The Transformer follows this overall architecture` —uses→ `The Transformer follows this overall architecture using stacked self-attention and point-wise, fully connected layers fo `  
  p.3 `[p03-b002]` · The Transformer follows this overall architecture using stacked self-attention and point-wise, fully connected layers for both the encoder and decoder
- **A007** `order for the model to make` —uses→ `Since our model contains no recurrence and no convolution, in order for the model to make use of the order of the sequen `  
  p.6 `[p06-b003]` · Since our model contains no recurrence and no convolution, in order for the model to make use of the order of the sequence, we must inject some inform
- **A008** `Our` —causes→ `Our results in Table 4 show that despite the lack of task-specific tuning our model performs surprisingly well, yielding `  
  p.10 `[p10-b003]` · Our results in Table 4 show that despite the lack of task-specific tuning our model performs surprisingly well, yielding better results than all previ
- **A009** `replacing the recurrent layers most commonly` —uses→ `In this work, we presented the Transformer, the first sequence transduction model based entirely on attention, replacing `  
  p.10 `[p10-b006]` · In this work, we presented the Transformer, the first sequence transduction model based entirely on attention, replacing the recurrent layers most com
- **A010** `many appear to exhibit behavior` —correlates→ `Not only do individual attention heads clearly learn to perform different tasks, many appear to exhibit behavior related `  
  p.7 `[p07-b003]` · Not only do individual attention heads clearly learn to perform different tasks, many appear to exhibit behavior related to the syntactic and semantic
- **A011** `Attention Is All` —uses→ `For English-French, we used the significantly larger WMT 2014 English-French dataset consisting of 36M sentences and spl `  
  p.7 `[p07-b007]` · For English-French, we used the significantly larger WMT 2014 English-French dataset consisting of 36M sentences and split tokens into a 32000 word-pi
- **A012** `We also experimented with` —uses→ `We also experimented with using learned positional embeddings [9] instead, and found that the two versions produced near `  
  p.6 `[p06-b006]` · We also experimented with using learned positional embeddings [9] instead, and found that the two versions produced nearly identical results (see Tabl
- **A013** `We also trained it in a semi-supervised setting` —uses→ `We also trained it in a semi-supervised setting, using the larger high-confidence and BerkleyParser corpora from with ap `  
  p.9 `[p09-b013]` · We also trained it in a semi-supervised setting, using the larger high-confidence and BerkleyParser corpora from with approximately 17M sentences [37]
- **A014** `Even our base model` —outperforms→ `Even our base model surpasses all previously published models and ensembles, at a fraction of the training cost of any o `  
  p.8 `[p08-b016]` · Even our base model surpasses all previously published models and ensembles, at a fraction of the training cost of any of the competitive models
- **A015** `The dominant sequence transduction models are` —uses→ `The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include a `  
  p.1 `[p01-b017]` · The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include an encoder and a decoder
- **A016** `We also` —uses→ `We also use the usual learned linear transformation and softmax function to convert the decoder output to predicted next `  
  p.5 `[p05-b023]` · We also use the usual learned linear transformation and softmax function to convert the decoder output to predicted next-token probabilities
- **A017** `be trained significantly faster than architectures` —uses→ `For translation tasks, the Transformer can be trained significantly faster than architectures based on recurrent or conv `  
  p.10 `[p10-b007]` · For translation tasks, the Transformer can be trained significantly faster than architectures based on recurrent or convolutional layers
- **A018** `Attention Is All` —uses→ `We used a vocabulary of 16K tokens for the WSJ only setting and a vocabulary of 32K tokens for the semi-supervised setti `  
  p.9 `[p09-b013]` · We used a vocabulary of 16K tokens for the WSJ only setting and a vocabulary of 32K tokens for the semi-supervised setting
- **A019** `our base models` —uses→ `For our base models using the hyperparameters described throughout the paper, each training step took about 0.4 seconds `  
  p.7 `[p07-b009]` · For our base models using the hyperparameters described throughout the paper, each training step took about 0.4 seconds
- **A020** `Attention Is All` —uses→ `Similar to the encoder, we employ residual connections around each of the sub-layers, followed by layer normalization `  
  p.3 `[p03-b005]` · Similar to the encoder, we employ residual connections around each of the sub-layers, followed by layer normalization
- **A021** `The two most commonly` —uses→ `The two most commonly used attention functions are additive attention [2], and dot-product (multiplicative) attention `  
  p.4 `[p04-b011]` · The two most commonly used attention functions are additive attention [2], and dot-product (multiplicative) attention
- **A022** `Additive attention computes the compatibility function` —uses→ `Additive attention computes the compatibility function using a feed-forward network with a single hidden layer `  
  p.4 `[p04-b011]` · Additive attention computes the compatibility function using a feed-forward network with a single hidden layer
- **A023** `The code we` —uses→ `The code we used to train and evaluate our models is available at https://github.com/ tensorflow/tensor2tensor `  
  p.10 `[p10-b009]` · The code we used to train and evaluate our models is available at https://github.com/ tensorflow/tensor2tensor
- **A024** `Attention Is All` —uses→ `We employ a residual connection [11] around each of the two sub-layers, followed by layer normalization [1] `  
  p.3 `[p03-b004]` · We employ a residual connection [11] around each of the two sub-layers, followed by layer normalization [1]
- **A025** `Attention Is All` —uses→ `We trained on the standard WMT 2014 English-German dataset consisting of about 4.5 million sentence pairs `  
  p.7 `[p07-b007]` · We trained on the standard WMT 2014 English-German dataset consisting of about 4.5 million sentence pairs
- **A026** `The Transformer (big) model trained for English-to-French` —uses→ `The Transformer (big) model trained for English-to-French used dropout rate Pdrop = 0.1, instead of 0.3 `  
  p.8 `[p08-b017]` · The Transformer (big) model trained for English-to-French used dropout rate Pdrop = 0.1, instead of 0.3
- **A027** `Attention Is All` —uses→ `For the base models, we used a single model obtained by averaging the last 5 checkpoints `  
  p.8 `[p08-b018]` · For the base models, we used a single model obtained by averaging the last 5 checkpoints
- **A028** `attention mechanisms are` —uses→ `however, such attention mechanisms are used in conjunction with a recurrent network `  
  p.2 `[p02-b004]` · however, such attention mechanisms are used in conjunction with a recurrent network
- **A029** `Attention Is All` —uses→ `In this work, we use sine and cosine functions of different frequencies: `  
  p.6 `[p06-b004]` · In this work, we use sine and cosine functions of different frequencies:
- **A030** `The Transformer` —uses→ `The Transformer uses multi-head attention in three different ways: `  
  p.5 `[p05-b014]` · The Transformer uses multi-head attention in three different ways:
- **A031** `Motivating our` —uses→ `Motivating our use of self-attention we consider three desiderata `  
  p.6 `[p06-b009]` · Motivating our use of self-attention we consider three desiderata
- **A032** `Attention Is All` —uses→ `In this work we employ h = 8 parallel attention layers, or heads `  
  p.5 `[p05-b012]` · In this work we employ h = 8 parallel attention layers, or heads
- **A033** `Attention Is All` —uses→ `We used beam search as described in the previous section `  
  p.9 `[p09-b008]` · We used beam search as described in the previous section
- **A034** `Attention Is All` —uses→ `Using the output embedding to improve language models `  
  p.12 `[p12-b011]` · Using the output embedding to improve language models
- **A035** `each of these we` —uses→ `For each of these we use dk = dv = dmodel/h = 64 `  
  p.5 `[p05-b012]` · For each of these we use dk = dv = dmodel/h = 64
- **A036** `Attention Is All` —reports→ `Recurrent neural networks, long short-term memory [13] and gated recurrent [7] neural networks in particular, have been  `  
  p.2 `[p02-b002]` · Recurrent neural networks, long short-term memory [13] and gated recurrent [7] neural networks in particular, have been firmly established as state of
- **A037** `respectively` —reports→ `Instead of performing a single attention function with dmodel-dimensional keys, values and queries, we found it benefici `  
  p.4 `[p04-b014]` · Instead of performing a single attention function with dmodel-dimensional keys, values and queries, we found it beneficial to linearly project the que
- **A038** `from the English-to-German base translation model` —reports→ `We performed only a small number of experiments to select the dropout, both attention and residual (section 5.4), learni `  
  p.9 `[p09-b014]` · We performed only a small number of experiments to select the dropout, both attention and residual (section 5.4), learning rates and beam size on the 
- **A039** `outputs at positions less than i` —reports→ `This masking, combined with fact that the output embeddings are offset by one position, ensures that the predictions for `  
  p.3 `[p03-b005]` · This masking, combined with fact that the output embeddings are offset by one position, ensures that the predictions for position i can depend only on
- **A040** `multi-head attention and the parameter-free position` —reports→ `Noam proposed scaled dot-product attention, multi-head attention and the parameter-free position representation and beca `  
  p.1 `[p01-b018]` · Noam proposed scaled dot-product attention, multi-head attention and the parameter-free position representation and became the other person involved i
- **A041** `it has extremely small gradients 4` —reports→ `We suspect that for large values of dk, the dot products grow large in magnitude, pushing the softmax function into regi `  
  p.4 `[p04-b012]` · We suspect that for large values of dk, the dot products grow large in magnitude, pushing the softmax function into regions where it has extremely sma
- **A042** `pages 433–440` —reports→ `In Proceedings of the 21st International Conference on Computational Linguistics and 44th Annual Meeting of the ACL, pag `  
  p.12 `[p12-b010]` · In Proceedings of the 21st International Conference on Computational Linguistics and 44th Annual Meeting of the ACL, pages 433–440
- **A043** `pages 832–841` —reports→ `In Proceedings of the 2009 Conference on Empirical Methods in Natural Language Processing, pages 832–841 `  
  p.11 `[p11-b019]` · In Proceedings of the 2009 Conference on Empirical Methods in Natural Language Processing, pages 832–841
- **A044** `2016` —reports→ `In Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, pages 770–778, 2016 `  
  p.11 `[p11-b013]` · In Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition, pages 770–778, 2016
- **A045** `Ruslan Salakhutdi-` —reports→ `[33] Nitish Srivastava, Geoffrey E Hinton, Alex Krizhevsky, Ilya Sutskever, and Ruslan Salakhutdi- `  
  p.12 `[p12-b017]` · [33] Nitish Srivastava, Geoffrey E Hinton, Alex Krizhevsky, Ilya Sutskever, and Ruslan Salakhutdi-
- **A046** `gap between human and machine translation` —reports→ `Google’s neural machine translation system: Bridging the gap between human and machine translation `  
  p.12 `[p12-b027]` · Google’s neural machine translation system: Bridging the gap between human and machine translation
- **A047** `Ko-` —reports→ `[18] Nal Kalchbrenner, Lasse Espeholt, Karen Simonyan, Aaron van den Oord, Alex Graves, and Ko- `  
  p.11 `[p11-b026]` · [18] Nal Kalchbrenner, Lasse Espeholt, Karen Simonyan, Aaron van den Oord, Alex Graves, and Ko-
- **A048** `Learning phrase` —reports→ `Learning phrase representations using rnn encoder-decoder for statistical machine translation `  
  p.11 `[p11-b002]` · Learning phrase representations using rnn encoder-decoder for statistical machine translation

## 被规则拒绝（不是断言）

- relation_needs_numeric_object：Lukasz and Aidan spent countless long days designing various parts of and implementing tensor2tensor `[p01-b018]`
- relation_needs_numeric_object：Recent work has achieved significant improvements in computational efficiency through factorization  `[p02-b003]`
- relation_needs_numeric_object：while also improving model performance in case of the latter `[p02-b003]`
- relation_needs_numeric_object：The Transformer allows for significantly more parallelization and can reach a new state of the art i `[p02-b005]`
- relation_needs_numeric_object：The goal of reducing sequential computation also forms the foundation of the Extended Neural GPU [16 `[p02-b007]`
- relation_needs_numeric_object：In the Transformer this is reduced to a constant number of operations, albeit at the cost of reduced `[p02-b007]`
- subordinate_fragment：due to averaging attention-weighted positions, an effect we counteract with Multi-Head Attention as  `[p02-b007]`
- relation_needs_numeric_object：We compute the dot products of the query with all keys, divide each by √dk, and apply a softmax func `[p04-b006]`
- subordinate_fragment：While the two are similar in theoretical complexity, dot-product attention is much faster and more s `[p04-b011]`
- subordinate_fragment：While for small values of dk the two mechanisms perform similarly, additive attention outperforms do `[p04-b012]`
- subordinate_fragment：These are concatenated and once again projected, resulting in the final values, as depicted in Figur `[p05-b001]`
- subordinate_fragment：Where the projections are parameter matrices W Q `[p05-b005]`
- subordinate_fragment：Due to the reduced dimension of each head, the total computational cost is similar to that of single `[p05-b012]`
- subordinate_fragment：While the linear transformations are the same across different positions, they use different paramet `[p05-b021]`
- subordinate_fragment：Similarly to other sequence transduction models, we use learned embeddings to convert the input toke `[p05-b023]`
- subordinate_fragment：where pos is the position and i is the dimension `[p06-b005]`
- subordinate_fragment：because we hypothesized it would allow the model to easily learn to attend by relative positions, si `[p06-b005]`
- subordinate_fragment：because it may allow the model to extrapolate to sequence lengths longer than the ones encountered d `[p06-b006]`
- subordinate_fragment：As noted in Table 1, a self-attention layer connects all positions with a constant number of sequent `[p06-b012]`
- subordinate_fragment：whereas a recurrent layer requires O(n) sequential operations `[p06-b012]`
