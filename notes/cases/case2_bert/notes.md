# BERT: Pre-training of Deep Bidirectional Transformers for

*Language Understanding · Jacob Devlin Ming-Wei Chang Kenton Lee Kristina Toutanova Google AI Language {jacobdevlin,mingweichang,kentonl,kristout}@google.com*

来源：D:\ppt-work\candidates\bert.pdf · 共 16 页 · 解析后端 pymupdf · 锚点格式 `pNN-bNNN`

## 论文卡片

| 字段 | 内容 | 原文定位 |
|---|---|---|
| 研究问题 | We introduce a new language representa- tion model called BERT, which stands for Bidirectional Encoder Representations from Transformers. It obtains new state-o | p.1 [p01-b005]、p.1 [p01-b007] |
| 研究数据 | Dur- ing pre-training, the model is trained on unlabeled data over different pre-training tasks. Sentence pairs are packed together into a single sequence. | p.3 [p03-b033]、p.4 [p04-b002] |
| 方法条件 | For ﬁne- tuning, the BERT model is ﬁrst initialized with the pre-trained parameters, and all of the param- eters are ﬁne-tuned using labeled data from the downs | p.3 [p03-b033]、p.3 [p03-b033] |
| 主要发现 | Both BERTBASE and BERTLARGE outperform all sys- tems on all tasks by a substantial margin, obtaining 4.5% and 7.0% respective average accuracy im- provement ove | p.6 [p06-b004]、p.6 [p06-b014] |
| 局限与前提 | 未报告 | — |

## 章节笔记

### Abstract  ·  p.1
- We introduce a new language representa- tion model called BERT, which stands for Bidirectional Encoder Representations from Transformers.  
  `p.1 [p01-b005]`
- Unlike recent language repre- sentation models (Peters et al., 2018a; Rad- ford et al., 2018), BERT is designed to pre- train deep bidirectional representations from unlabeled text by jointly conditioning on both left an  
  `p.1 [p01-b005]`
- As a re- sult, the pre-trained BERT model can be ﬁne- tuned with just one additional output layer to create state-of-the-art models for a wide range of tasks, such as question answering and language inference, without su  
  `p.1 [p01-b005]`

### 1 Introduction  ·  p.1
- Language model pre-training has been shown to be effective for improving many natural language processing tasks (Dai and Le, 2015; Peters et al., 2018a; Radford et al., 2018; Howard and Ruder, 2018).  
  `p.1 [p01-b009]`
- These include sentence-level tasks such as natural language inference (Bowman et al., 2015; Williams et al., 2018) and paraphrasing (Dolan and Brockett, 2005), which aim to predict the re- lationships between sentences b  
  `p.1 [p01-b009]`
- There are two existing strategies for apply- ing pre-trained language representations to down- stream tasks: feature-based and ﬁne-tuning.  
  `p.1 [p01-b010]`

### 2 Related Work  ·  p.2
- There is a long history of pre-training general lan- guage representations, and we brieﬂy review the most widely-used approaches in this section.  
  `p.2 [p02-b006]`

### 2.1 Unsupervised Feature-based Approaches  ·  p.2
- Learning widely applicable representations of words has been an active area of research for decades, including non-neural (Brown et al., 1992; Ando and Zhang, 2005; Blitzer et al., 2006) and neural (Mikolov et al., 2013;  
  `p.2 [p02-b008]`
- Pre-trained word embeddings are an integral part of modern NLP systems, of- fering signiﬁcant improvements over embeddings learned from scratch (Turian et al., 2010).  
  `p.2 [p02-b008]`
- To pre- train word embedding vectors, left-to-right lan- guage modeling objectives have been used (Mnih and Hinton, 2009), as well as objectives to dis- criminate correct from incorrect words in left and right context (M  
  `p.2 [p02-b008]`

### 2.2 Unsupervised Fine-tuning Approaches  ·  p.2
- As with the feature-based approaches, the ﬁrst works in this direction only pre-trained word em- bedding parameters from unlabeled text (Col- lobert and Weston, 2008).  
  `p.2 [p02-b012]`
- More recently, sentence or document encoders which produce contextual token representations have been pre-trained from unlabeled text and ﬁne-tuned for a supervised downstream task (Dai and Le, 2015; Howard and Ruder, 20  
  `p.2 [p02-b013]`
- The advantage of these approaches is that few parameters need to be learned from scratch.  
  `p.2 [p02-b013]`

### 2.3 Transfer Learning from Supervised Data  ·  p.3
- There has also been work showing effective trans- fer from supervised tasks with large datasets, such as natural language inference (Conneau et al., 2017) and machine translation (McCann et al., 2017).  
  `p.3 [p03-b031]`
- Computer vision research has also demon- strated the importance of transfer learning from large pre-trained models, where an effective recipe is to ﬁne-tune models pre-trained with Ima- geNet (Deng et al., 2009; Yosinski  
  `p.3 [p03-b031]`

### 3 BERT  ·  p.3
- We introduce BERT and its detailed implementa- tion in this section.  
  `p.3 [p03-b033]`
- There are two steps in our framework: pre-training and ﬁne-tuning.  
  `p.3 [p03-b033]`
- Dur- ing pre-training, the model is trained on unlabeled data over different pre-training tasks.  
  `p.3 [p03-b033]`

### 3.1 Pre-training BERT  ·  p.4
- Unlike Peters et al. (2018a) and Radford et al. (2018), we do not use traditional left-to-right or right-to-left language models to pre-train BERT.  
  `p.4 [p04-b005]`
- Instead, we pre-train BERT using two unsuper- vised tasks, described in this section.  
  `p.4 [p04-b005]`
- This step is presented in the left part of Figure 1.  
  `p.4 [p04-b005]`

### 3.2 Fine-tuning BERT  ·  p.5
- Fine-tuning is straightforward since the self- attention mechanism in the Transformer al- lows BERT to model many downstream tasks— whether they involve single text or text pairs—by swapping out the appropriate inputs an  
  `p.5 [p05-b009]`
- For applications involving text pairs, a common pattern is to independently encode text pairs be- fore applying bidirectional cross attention, such as Parikh et al. (2016); Seo et al. (2017).  
  `p.5 [p05-b009]`
- BERT instead uses the self-attention mechanism to unify these two stages, as encoding a concatenated text pair with self-attention effectively includes bidi- rectional cross attention between two sentences.  
  `p.5 [p05-b009]`

### 4 Experiments  ·  p.5
- In this section, we present BERT ﬁne-tuning re- sults on 11 NLP tasks.  
  `p.5 [p05-b014]`

### 4.1 GLUE  ·  p.5
- The General Language Understanding Evaluation (GLUE) benchmark (Wang et al., 2018a) is a col- lection of diverse natural language understanding tasks.  
  `p.5 [p05-b016]`
- Detailed descriptions of GLUE datasets are included in Appendix B.1.  
  `p.5 [p05-b016]`
- To ﬁne-tune on GLUE, we represent the input sequence (for single sentence or sentence pairs) as described in Section 3, and use the ﬁnal hid- den vector C ∈ RH corresponding to the ﬁrst input token ([CLS]) as the aggrega  
  `p.5 [p05-b017]`

### 4.2 SQuAD v1.1  ·  p.6
- The Stanford Question Answering Dataset (SQuAD v1.1) is a collection of 100k crowd- sourced question/answer pairs (Rajpurkar et al., 2016).  
  `p.6 [p06-b006]`
- Given a question and a passage from  
  `p.6 [p06-b006]`
- Wikipedia containing the answer, the task is to predict the answer text span in the passage.  
  `p.6 [p06-b009]`

### 4.3 SQuAD v2.0  ·  p.7
- The SQuAD 2.0 task extends the SQuAD 1.1 problem deﬁnition by allowing for the possibility that no short answer exists in the provided para- graph, making the problem more realistic.  
  `p.7 [p07-b013]`
- We use a simple approach to extend the SQuAD v1.1 BERT model for this task.  
  `p.7 [p07-b014]`
- We treat ques- tions that do not have an answer as having an an- swer span with start and end at the [CLS] to- ken.  
  `p.7 [p07-b014]`

### 4.4 SWAG  ·  p.7
- The Situations With Adversarial Generations (SWAG) dataset contains 113k sentence-pair com- pletion examples that evaluate grounded common- sense inference (Zellers et al., 2018).  
  `p.7 [p07-b024]`
- Given a sen- tence, the task is to choose the most plausible con- tinuation among four choices.  
  `p.7 [p07-b024]`
- When ﬁne-tuning on the SWAG dataset, we construct four input sequences, each containing the concatenation of the given sentence (sentence A) and a possible continuation (sentence B).  
  `p.7 [p07-b025]`

### 5 Ablation Studies  ·  p.7
- In this section, we perform ablation experiments over a number of facets of BERT in order to better understand their relative importance.  
  `p.7 [p07-b028]`
- BERTBASE 84.4 88.4 86.7 92.7 88.5 No NSP 83.9 84.9 86.5 92.6 87.9 LTR & No NSP 82.1 84.3 77.5 92.1 77.8 + BiLSTM 82.1 84.1 75.7 91.6 84.9  
  `p.8 [p08-b003]`

### 5.1 Effect of Pre-training Tasks  ·  p.8
- We demonstrate the importance of the deep bidi- rectionality of BERT by evaluating two pre- training objectives using exactly the same pre- training data, ﬁne-tuning scheme, and hyperpa- rameters as BERTBASE:  
  `p.8 [p08-b007]`
- No NSP: A bidirectional model which is trained using the “masked LM” (MLM) but without the “next sentence prediction” (NSP) task.  
  `p.8 [p08-b008]`
- LTR & No NSP: A left-context-only model which is trained using a standard Left-to-Right (LTR) LM, rather than an MLM.  
  `p.8 [p08-b008]`

### 5.2 Effect of Model Size  ·  p.8
- In this section, we explore the effect of model size on ﬁne-tuning task accuracy.  
  `p.8 [p08-b014]`
- We trained a number of BERT models with a differing number of layers, hidden units, and attention heads, while otherwise using the same hyperparameters and training pro- cedure as described previously.  
  `p.8 [p08-b014]`
- Results on selected GLUE tasks are shown in Table 6.  
  `p.8 [p08-b015]`

### 5.3 Feature-based Approach with BERT  ·  p.9
- All of the BERT results presented so far have used the ﬁne-tuning approach, where a simple classiﬁ- cation layer is added to the pre-trained model, and all parameters are jointly ﬁne-tuned on a down- stream task.  
  `p.9 [p09-b003]`
- However, the feature-based approach, where ﬁxed features are extracted from the pre- trained model, has certain advantages.  
  `p.9 [p09-b003]`
- First, not all tasks can be easily represented by a Trans- former encoder architecture, and therefore require a task-speciﬁc model architecture to be added.  
  `p.9 [p09-b003]`

### 6 Conclusion  ·  p.9
- Recent empirical improvements due to transfer learning with language models have demonstrated that rich, unsupervised pre-training is an integral part of many language understanding systems.  
  `p.9 [p09-b020]`
- In particular, these results enable even low-resource tasks to beneﬁt from deep unidirectional architec- tures.  
  `p.9 [p09-b020]`
- Our major contribution is further general- izing these ﬁndings to deep bidirectional architec- tures, allowing the same pre-trained model to suc- cessfully tackle a broad set of NLP tasks.  
  `p.9 [p09-b020]`

## 知识点

| id | 类型 | 条目 | 说明 | 定位 |
|---|---|---|---|---|
| K001 | metric | 80.5 % | ks, including pushing the GLUE score to 80.5% (7.7% point absolute improvement), | p.1 [p01-b007] |
| K002 | metric | 7.7 % | luding pushing the GLUE score to 80.5% (7.7% point absolute improvement), MultiN | p.1 [p01-b007] |
| K003 | metric | 86.7 % | lute improvement), MultiNLI accuracy to 86.7% (4.6% absolute improvement), SQuAD | p.1 [p01-b007] |
| K004 | metric | 4.6 % | provement), MultiNLI accuracy to 86.7% (4.6% absolute improvement), SQuAD v1.1 q | p.1 [p01-b007] |
| K005 | metric | 15 % | LM. In all of our experiments, we mask 15% of all WordPiece to- kens in each seq | p.4 [p04-b008] |
| K006 | metric | 80 % | he i-th token with (1) the [MASK] token 80% of the time (2) a random token 10% o | p.4 [p04-b009] |
| K007 | metric | 10 % | oken 80% of the time (2) a random token 10% of the time (3) the unchanged i-th t | p.4 [p04-b009] |
| K008 | metric | 50 % | A and B for each pre- training example, 50% of the time B is the actual next sen | p.4 [p04-b010] |
| K009 | metric | 4.5 % | asks by a substantial margin, obtaining 4.5% and 7.0% respective average accurac | p.6 [p06-b004] |
| K010 | metric | 7.0 % | substantial margin, obtaining 4.5% and 7.0% respective average accuracy im- prov | p.6 [p06-b004] |
| K011 | metric | 4.6 % | eported GLUE task, MNLI, BERT obtains a 4.6% absolute accuracy improvement. On t | p.6 [p06-b004] |
| K012 | metric | +1.5 F1 | tperforms the top leaderboard system by +1.5 F1 in ensembling and +1.3 F1 as a s | p.6 [p06-b014] |
| K013 | metric | +1.3 F1 | ard system by +1.5 F1 in ensembling and +1.3 F1 as a single system. In fact, our | p.6 [p06-b014] |
| K014 | metric | 0.4 F1 | tuning data, we only lose 0.1-0.4 F1, still outper- forming all existing sys | p.7 [p07-b011] |
| K015 | metric | +5.1 F1 | one of their com- ponents. We observe a +5.1 F1 improvement over the previous be | p.7 [p07-b022] |
| K016 | metric | +27.1 % | authors’ baseline ESIM+ELMo sys- tem by +27.1% and OpenAI GPT by 8.3%. | p.7 [p07-b026] |
| K017 | metric | 8.3 % | Mo sys- tem by +27.1% and OpenAI GPT by 8.3%. | p.7 [p07-b026] |
| K018 | metric | 0.3 F1 | pre-trained Transformer, which is only 0.3 F1 behind ﬁne-tuning the entire model | p.9 [p09-b018] |
| K019 | metric | 80 % | • 80% of the time: Replace the word with the | p.12 [p12-b034] |
| K020 | metric | 10 % | • 10% of the time: Replace the word with a ra | p.12 [p12-b036] |
| K021 | metric | 1.5 % | ause random replacement only occurs for 1.5% of all tokens (i.e., 10% of 15%), t | p.12 [p12-b040] |
| K022 | metric | 15 % | rs for 1.5% of all tokens (i.e., 10% of 15%), this does not seem to harm the mod | p.12 [p12-b040] |
| K023 | metric | 50 % | the second receives the B embed- ding. 50% of the time B is the actual next sent | p.13 [p13-b037] |
| K024 | metric | 15 % | zation with a uni- form masking rate of 15%, and no special consid- eration give | p.13 [p13-b037] |
| K025 | metric | 4 days | U chips total). Each pre- training took 4 days to complete. | p.13 [p13-b040] |
| K026 | metric | 90 % | e model with sequence length of 128 for 90% of the steps. Then, we train the res | p.13 [p13-b041] |
| K027 | metric | 10 % | % of the steps. Then, we train the rest 10% of the steps of sequence of 512 to l | p.13 [p13-b041] |
| K028 | metric | 1.0 % | ? Answer: Yes, BERTBASE achieves almost 1.0% additional accuracy on MNLI when tr | p.16 [p16-b005] |
| K029 | metric | 15 % | lower than LTR pre-training, since only 15% of words are predicted in each batch | p.16 [p16-b006] |
| K030 | metric | 80 % | 80% 10% 10% 84.2 95.4 94.9 100% 0% 0% 84.3 | p.16 [p16-b022] |
| K031 | metric | 10 % | 80% 10% 10% 84.2 95.4 94.9 100% 0% 0% 84.3 94.9 | p.16 [p16-b022] |
| K032 | metric | 100 % | 80% 10% 10% 84.2 95.4 94.9 100% 0% 0% 84.3 94.9 94.0 80% 0% 20% 84.1 95 | p.16 [p16-b022] |
| K033 | metric | 0 % | 80% 10% 10% 84.2 95.4 94.9 100% 0% 0% 84.3 94.9 94.0 80% 0% 20% 84.1 95.2 | p.16 [p16-b022] |
| K034 | metric | 20 % | 4 94.9 100% 0% 0% 84.3 94.9 94.0 80% 0% 20% 84.1 95.2 94.6 80% 20% 0% 84.4 95.2  | p.16 [p16-b022] |
| K035 | figure | Figure 1 | Overall pre-training and ﬁne-tuning procedures for BERT. Apart from output layer | p.3 [p03-b028] |
| K036 | figure | Figure 2 | BERT input representation. The input embeddings are the sum of the token embeddi | p.5 [p05-b005] |
| K037 | figure | Figure 3 | Differences in pre-training model architectures. BERT uses a bidirectional Trans | p.13 [p13-b027] |
| K038 | figure | Figure 4 | Illustrations of Fine-tuning BERT on Different Tasks. | p.15 [p15-b060] |
| K039 | figure | Figure 5 | presents MNLI Dev accuracy after ﬁne- tuning from a checkpoint that has been pre | p.16 [p16-b004] |
| K040 | table | Table 1 | GLUE Test results, scored by the evaluation server (https://gluebenchmark.com/le | p.6 [p06-b002] |
| K041 | table | Table 2 | shows top leaderboard entries as well as results from top published systems (Seo | p.6 [p06-b013] |
| K042 | table | Table 3 | SQuAD 2.0 results. We exclude entries that use BERT as one of their components. | p.7 [p07-b010] |
| K043 | table | Table 4 | SWAG Dev and Test accuracies. †Human per- formance is measured with 100 samples, | p.7 [p07-b020] |
| K044 | table | Table 5 | Ablation over the pre-training tasks using the BERTBASE architecture. “No NSP” i | p.8 [p08-b004] |
| K045 | table | Table 6 | Ablation over BERT model size. #L = the number of layers; #H = hidden size; #A = | p.9 [p09-b008] |
| K046 | table | Table 7 | CoNLL-2003 Named Entity Recognition re- sults. Hyperparameters were selected usi | p.9 [p09-b015] |
| K047 | table | Table 8 | Ablation over different masking strategies. | p.16 [p16-b023] |
| K048 | term | OpenAI GPT | 在论文中出现 15 次 | p.1 [p01-b010] |
| K049 | term | BERTLARGE | 在论文中出现 14 次 | p.3 [p03-b038] |
| K050 | term | Proceedings | 在论文中出现 14 次 | p.10 [p10-b003] |
| K051 | term | Transformer | 在论文中出现 12 次 | p.1 [p01-b011] |
| K052 | term | BERTBASE | 在论文中出现 12 次 | p.3 [p03-b038] |
| K053 | term | Section | 在论文中出现 10 次 | p.4 [p04-b010] |
| K054 | term | SQuAD | 在论文中出现 9 次 | p.1 [p01-b007] |
| K055 | term | Association | 在论文中出现 9 次 | p.10 [p10-b010] |
| K056 | term | Peters | 在论文中出现 8 次 | p.1 [p01-b005] |
| K057 | term | Figure | 在论文中出现 8 次 | p.3 [p03-b033] |
| K058 | term | Table | 在论文中出现 8 次 | p.6 [p06-b004] |
| K059 | term | Radford | 在论文中出现 7 次 | p.1 [p01-b009] |
| K060 | term | Conference | 在论文中出现 7 次 | p.10 [p10-b023] |
| K061 | term | Appendix | 在论文中出现 6 次 | p.4 [p04-b009] |
| K062 | term | Single | 在论文中出现 6 次 | p.7 [p07-b003] |
| K063 | term | Advances | 在论文中出现 6 次 | p.10 [p10-b029] |
| K064 | term | There | 在论文中出现 5 次 | p.1 [p01-b010] |
| K065 | term | However | 在论文中出现 5 次 | p.5 [p05-b006] |
| K066 | term | Ensemble | 在论文中出现 5 次 | p.7 [p07-b002] |
| K067 | term | Computational Linguistics | 在论文中出现 5 次 | p.10 [p10-b003] |
| K068 | term | Tjong Kim Sang | 在论文中出现 4 次 | p.1 [p01-b009] |
| K069 | term | Meulder | 在论文中出现 4 次 | p.1 [p01-b009] |
| K070 | term | Rajpurkar | 在论文中出现 4 次 | p.1 [p01-b009] |
| K071 | term | Vaswani | 在论文中出现 4 次 | p.1 [p01-b011] |
| K072 | term | Learning | 在论文中出现 4 次 | p.2 [p02-b008] |
| K073 | term | Input | 在论文中出现 4 次 | p.4 [p04-b001] |
| K074 | term | WordPiece | 在论文中出现 4 次 | p.4 [p04-b002] |
| K075 | term | BiLSTM | 在论文中出现 4 次 | p.6 [p06-b001] |
| K076 | term | Human | 在论文中出现 4 次 | p.7 [p07-b002] |
| K077 | term | TriviaQA | 在论文中出现 4 次 | p.7 [p07-b004] |
| K078 | term | Additional | 在论文中出现 4 次 | p.7 [p07-b028] |
| K079 | term | Samuel | 在论文中出现 4 次 | p.10 [p10-b011] |
| K080 | term | EMNLP | 在论文中出现 4 次 | p.10 [p10-b012] |

## 不确定与未报告
- 卡片字段「局限与前提」未找到可引用正文：没有命中该字段的关键词，宁可不写也不臆测
- 197 个文本块因 PDF 字间空格丢失未被引用（仅保留锚点）
