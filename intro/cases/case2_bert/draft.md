# BERT: Pre-training of Deep Bidirectional Transformers for — 引言与相关工作（草稿）

## 1 研究背景

- We introduce a new language representation model called BERT, which stands for Bidirectional Encoder Representations from Transformers.
- Unlike recent language representation models (Peters et al., 2018a; Radford et al., 2018), BERT is designed to pretrain deep bidirectional representations from unlabeled text by jointly conditioning on both left and right context in all layers.
- BERT is conceptually simple and empirically powerful.
- It obtains new state-of-the-art results on eleven natural language processing tasks, including pushing the GLUE score to 80.5% (7.7% point absolute improvement), MultiNLI accuracy to 86.7% (4.6% absolute improvement), SQuAD v1.1 question answering Test F1 to 93.2 (1.5 point absolute improvement) and SQuAD v2.0 Test F1 to 83.1 (5.1 point absolute improvement).

## 2 相关工作

### 2.2 方法与技术路线

- There is a long history of pre-training general language representations, and we brieﬂy review the most widely-used approaches in this section.
- Learning widely applicable representations of words has been an active area of research for decades, including non-neural (Brown et al., 1992; Ando and Zhang, 2005; Blitzer et al., 2006) and neural (Mikolov et al., 2013; Pennington et al., 2014) methods.
### 2.4 其他相关工作

- Pre-trained word embeddings are an integral part of modern NLP systems, offering signiﬁcant improvements over embeddings learned from scratch (Turian et al., 2010).
### 2.2 方法与技术路线

- These approaches have been generalized to coarser granularities, such as sentence embeddings (Kiros et al., 2015; Logeswaran and Lee, 2018) or paragraph embeddings (Le and Mikolov, 2014). The winograd schema 
### 2.1 问题设定

- To train sentence representations, prior work has used objectives to rank candidate next sentences (Jernite et al., 2017; Logeswaran and Lee, 2018), left-to-right generation of next sentence words given a representation of the previous sentence (Kiros et al., 2015), or denoising autoencoder derived objectives (Hill et al., 2016).
### 2.4 其他相关工作

- ELMo and its predecessor (Peters et al., 2017, 2018a) generalize traditional word embedding research along a different dimension.

## 3 研究空白

- The major limitation is that standard language models are unidirectional, and this limits the choice of architectures that can be used during pre-training.

## 4 本文贡献

- We argue that current techniques restrict the power of the pre-trained representations, especially for the ﬁne-tuning approaches.
- In this paper, we improve the ﬁne-tuning based approaches by proposing BERT: Bidirectional Encoder Representations from Transformers.
- • We demonstrate the importance of bidirectional pre-training for language representations.
- • We show that pre-trained representations reduce the need for many heavily-engineered taskspeciﬁc architectures.

