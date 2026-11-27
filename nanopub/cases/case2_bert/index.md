# 断言清单：BERT: Pre-training of Deep Bidirectional Transformers for

来源：D:\ppt-work\candidates\bert.pdf · 16 页 · 作者 Language Understanding · Jacob Devlin Ming-Wei Chang Kenton  · 年份 2018

共 60 条断言，58 条被规则拒绝。

- **A001** `BERT` —achieves→ `80.5 %`  
  p.1 `[p01-b007]` · It obtains new state-of-the-art results on eleven natural language processing tasks, including pushing the GLUE score to 80.5% (7.7% point absolute im
- **A002** `Both BERTBASE and BERTLARGE` —outperforms→ `4.5 %`  
  p.6 `[p06-b004]` · Both BERTBASE and BERTLARGE outperform all systems on all tasks by a substantial margin, obtaining 4.5% and 7.0% respective average accuracy improveme
- **A003** `BERT` —achieves→ `4.6 %`  
  p.6 `[p06-b004]` · For the largest and most widely reported GLUE task, MNLI, BERT obtains a 4.6% absolute accuracy improvement
- **A004** `Our best performing system` —outperforms→ `1.5 F1`  
  p.6 `[p06-b014]` · Our best performing system outperforms the top leaderboard system by +1.5 F1 in ensembling
- **A005** `BERTLARGE` —outperforms→ `27.1 %`  
  p.7 `[p07-b026]` · BERTLARGE outperforms the authors’ baseline ESIM+ELMo system by +27.1%
- **A006** `We observe a +5.1 F1` —improves→ `5.1 F1`  
  p.7 `[p07-b022]` · We observe a +5.1 F1 improvement over the previous best system
- **A007** `SQuAD v2.0 Test F1 to 83.1 (5.1 point absolute` —improves→ `5.1 point`  
  p.1 `[p01-b007]` · SQuAD v2.0 Test F1 to 83.1 (5.1 point absolute improvement)
- **A008** `BERT` —uses→ `The ﬁne-tuning approach, such as the Generative Pre-trained Transformer (OpenAI GPT) (Radford et al., 2018), introduces  `  
  p.1 `[p01-b010]` · The ﬁne-tuning approach, such as the Generative Pre-trained Transformer (OpenAI GPT) (Radford et al., 2018), introduces minimal task-speciﬁc parameter
- **A009** `left-to-right language modeling objectives have been` —uses→ `To pretrain word embedding vectors, left-to-right language modeling objectives have been used (Mnih and Hinton, 2009), a `  
  p.2 `[p02-b008]` · To pretrain word embedding vectors, left-to-right language modeling objectives have been used (Mnih and Hinton, 2009), as well as objectives to discri
- **A010** `and Natural Language Inference (NLI) are` —uses→ `Task #2: Next Sentence Prediction (NSP) Many important downstream tasks such as Question Answering (QA) and Natural Lang `  
  p.4 `[p04-b010]` · Task #2: Next Sentence Prediction (NSP) Many important downstream tasks such as Question Answering (QA) and Natural Language Inference (NLI) are based
- **A011** `from the corpus (labeled as NotNext)` —reports→ `50.0 %`  
  p.4 `[p04-b010]` · Speciﬁcally, when choosing the sentences A and B for each pretraining example, 50% of the time B is the actual next sentence that follows A (labeled a
- **A012** `BERT instead` —uses→ `BERT instead uses the self-attention mechanism to unify these two stages, as encoding a concatenated text pair with self `  
  p.5 `[p05-b009]` · BERT instead uses the self-attention mechanism to unify these two stages, as encoding a concatenated text pair with self-attention effectively include
- **A013** `All of the` —causes→ `All of the results in the paper can be replicated in at most 1 hour on a single Cloud TPU, or a few hours on a GPU, star `  
  p.5 `[p05-b012]` · All of the results in the paper can be replicated in at most 1 hour on a single Cloud TPU, or a few hours on a GPU, starting from the exact same pre-t
- **A014** `BERT by evaluating two pretraining objectives` —uses→ `We demonstrate the importance of the deep bidirectionality of BERT by evaluating two pretraining objectives using exactl `  
  p.8 `[p08-b007]` · We demonstrate the importance of the deep bidirectionality of BERT by evaluating two pretraining objectives using exactly the same pretraining data, ﬁ
- **A015** `larger models` —causes→ `We can see that larger models lead to a strict accuracy improvement across all four datasets, even for MRPC which only h `  
  p.8 `[p08-b015]` · We can see that larger models lead to a strict accuracy improvement across all four datasets, even for MRPC which only has 3,600 labeled training exam
- **A016** `scaling to extreme model sizes also` —causes→ `However, we believe that this is the ﬁrst work to demonstrate convincingly that scaling to extreme model sizes also lead `  
  p.8 `[p08-b016]` · However, we believe that this is the ﬁrst work to demonstrate convincingly that scaling to extreme model sizes also leads to large improvements on ver
- **A017** `Both of these prior works` —uses→ `Both of these prior works used a featurebased approach — we hypothesize that when the model is ﬁne-tuned directly on the `  
  p.9 `[p09-b001]` · Both of these prior works used a featurebased approach — we hypothesize that when the model is ﬁne-tuned directly on the downstream tasks and uses onl
- **A018** `All of the BERT results presented so far have` —uses→ `All of the BERT results presented so far have used the ﬁne-tuning approach, where a simple classiﬁ- cation layer is adde `  
  p.9 `[p09-b003]` · All of the BERT results presented so far have used the ﬁne-tuning approach, where a simple classiﬁ- cation layer is added to the pre-trained model, an
- **A019** `BERT` —uses→ `It is critical to use a document-level corpus rather than a shufﬂed sentence-level corpus such as the Billion Word Bench `  
  p.5 `[p05-b007]` · It is critical to use a document-level corpus rather than a shufﬂed sentence-level corpus such as the Billion Word Benchmark (Chelba et al., 2013) in 
- **A020** `the previously mentioned unidirectionality constraint by` —uses→ `BERT alleviates the previously mentioned unidirectionality constraint by using a “masked language model” (MLM) pre-train `  
  p.1 `[p01-b012]` · BERT alleviates the previously mentioned unidirectionality constraint by using a “masked language model” (MLM) pre-training objective, inspired by the
- **A021** `it can be` —uses→ `former is often referred to as a “Transformer encoder” while the left-context-only version is referred to as a “Transfor `  
  p.4 `[p04-b007]` · former is often referred to as a “Transformer encoder” while the left-context-only version is referred to as a “Transformer decoder” since it can be u
- **A022** `BERT` —uses→ `We use Adam with learning rate of 1e-4, β1 = 0.9, β2 = 0.999, L2 weight decay of 0.01, learning rate warmup over the ﬁrs `  
  p.13 `[p13-b039]` · We use Adam with learning rate of 1e-4, β1 = 0.9, β2 = 0.999, L2 weight decay of 0.01, learning rate warmup over the ﬁrst 10,000 steps, and linear dec
- **A023** `all of the parameters are ﬁne-tuned` —uses→ `For ﬁnetuning, the BERT model is ﬁrst initialized with the pre-trained parameters, and all of the parameters are ﬁne-tun `  
  p.3 `[p03-b033]` · For ﬁnetuning, the BERT model is ﬁrst initialized with the pre-trained parameters, and all of the parameters are ﬁne-tuned using labeled data from the
- **A024** `is a multi-layer bidirectional Transformer encoder` —uses→ `Model Architecture BERT’s model architecture is a multi-layer bidirectional Transformer encoder based on the original im `  
  p.3 `[p03-b036]` · Model Architecture BERT’s model architecture is a multi-layer bidirectional Transformer encoder based on the original implementation described in Vasw
- **A025** `0% 0% 100% 83.6 94.9 94.6` —reports→ `80.0 %`  
  p.16 `[p16-b022]` · 80% 10% 10% 84.2 95.4 94.9 100% 0% 0% 84.3 94.9 94.0 80% 0% 20% 84.1 95.2 94.6 80% 20% 0% 84.4 95.2 94.7 0% 20% 80% 83.7 94.8 94.6 0% 0% 100% 83.6 94.
- **A026** `BERT` —uses→ `In Section 3.1, we mention that BERT uses a mixed strategy for masking the target tokens when pre-training with the mask `  
  p.16 `[p16-b008]` · In Section 3.1, we mention that BERT uses a mixed strategy for masking the target tokens when pre-training with the masked language model (MLM) object
- **A027** `j ≥ i is` —uses→ `The score of a candidate span from position i to position j is deﬁned as S·Ti + E·Tj, and the maximum scoring span where `  
  p.6 `[p06-b012]` · The score of a candidate span from position i to position j is deﬁned as S·Ti + E·Tj, and the maximum scoring span where j ≥ i is used as a prediction
- **A028** `The numbers in the left part of the table` —reports→ `80.0 %`  
  p.16 `[p16-b025]` · The numbers in the left part of the table represent the probabilities of the speciﬁc strategies used during MLM pre-training (BERT uses 80%, 10%, 10%)
- **A029** `which` —uses→ `which uses unidirectional language models for pre-training, BERT uses masked language models to enable pretrained deep b `  
  p.2 `[p02-b002]` · which uses unidirectional language models for pre-training, BERT uses masked language models to enable pretrained deep bidirectional representations
- **A030** `no special consideration given to partial word pieces` —reports→ `15.0 %`  
  p.13 `[p13-b037]` · The LM masking is applied after WordPiece tokenization with a uniform masking rate of 15%, and no special consideration given to partial word pieces
- **A031** `we also` —uses→ `In addition to the masked language model, we also use a “next sentence prediction” task that jointly pretrains text-pair `  
  p.2 `[p02-b001]` · In addition to the masked language model, we also use a “next sentence prediction” task that jointly pretrains text-pair representations
- **A032** `since it can` —uses→ `(c) this it is strictly less powerful than a deep bidirectional model, since it can use both left and right context at e `  
  p.8 `[p08-b012]` · (c) this it is strictly less powerful than a deep bidirectional model, since it can use both left and right context at every layer
- **A033** `BERT` —uses→ `In the input to BERT, we use a case-preserving WordPiece model, and we include the maximal document context provided by  `  
  p.9 `[p09-b004]` · In the input to BERT, we use a case-preserving WordPiece model, and we include the maximal document context provided by the data
- **A034** `The ﬁnal hidden state corresponding to this token is` —uses→ `The ﬁnal hidden state corresponding to this token is used as the aggregate sequence representation for classiﬁcation tas `  
  p.4 `[p04-b002]` · The ﬁnal hidden state corresponding to this token is used as the aggregate sequence representation for classiﬁcation tasks
- **A035** `the pre-training corpus we` —uses→ `For the pre-training corpus we use the BooksCorpus (800M words) (Zhu et al., 2015) and English Wikipedia (2,500M words) `  
  p.5 `[p05-b007]` · For the pre-training corpus we use the BooksCorpus (800M words) (Zhu et al., 2015) and English Wikipedia (2,500M words)
- **A036** `128 for 90% of the steps` —reports→ `90.0 %`  
  p.13 `[p13-b041]` · To speed up pretraing in our experiments, we pre-train the model with sequence length of 128 for 90% of the steps
- **A037** `expected` —uses→ `However, as expected, using only the MASK strategy was problematic when applying the featurebased approach to NER `  
  p.16 `[p16-b026]` · However, as expected, using only the MASK strategy was problematic when applying the featurebased approach to NER
- **A038** `BERT` —uses→ `We use the representation of the ﬁrst sub-token as the input to the token-level classiﬁer over the NER label set `  
  p.9 `[p09-b016]` · We use the representation of the ﬁrst sub-token as the input to the token-level classiﬁer over the NER label set
- **A039** `15% of tokens in each batch` —reports→ `15.0 %`  
  p.12 `[p12-b041]` · Compared to standard langauge model training, the masked LM only make predictions on 15% of tokens in each batch
- **A040** `• GPT` —uses→ `• GPT uses a sentence separator ([SEP]) and classiﬁer token ([CLS]) which are only introduced at ﬁne-tuning time `  
  p.14 `[p14-b007]` · • GPT uses a sentence separator ([SEP]) and classiﬁer token ([CLS]) which are only introduced at ﬁne-tuning time
- **A041** `BERT` —uses→ `We use a gelu activation (Hendrycks and Gimpel, 2016) rather than the standard relu, following OpenAI GPT `  
  p.13 `[p13-b039]` · We use a gelu activation (Hendrycks and Gimpel, 2016) rather than the standard relu, following OpenAI GPT
- **A042** `Our GLUE` —causes→ `Our GLUE results in Table1 are obtained from https://gluebenchmark.com/ leaderboard and https://blog `  
  p.14 `[p14-b015]` · Our GLUE results in Table1 are obtained from https://gluebenchmark.com/ leaderboard and https://blog
- **A043** `ing and auto-encoder objectives have been` —uses→ `ing and auto-encoder objectives have been used for pre-training such models (Howard and Ruder, 2018 `  
  p.3 `[p03-b029]` · ing and auto-encoder objectives have been used for pre-training such models (Howard and Ruder, 2018
- **A044** `still outperforming all existing systems by a wide margin.12` —reports→ `0.4 F1`  
  p.7 `[p07-b011]` · tuning data, we only lose 0.1-0.4 F1, still outperforming all existing systems by a wide margin.12
- **A045** `which` —uses→ `which uses a shallow concatenation of independently trained left-to-right and right-to-left LMs `  
  p.2 `[p02-b002]` · which uses a shallow concatenation of independently trained left-to-right and right-to-left LMs
- **A046** `the model is` —uses→ `During pre-training, the model is trained on unlabeled data over different pre-training tasks `  
  p.3 `[p03-b033]` · During pre-training, the model is trained on unlabeled data over different pre-training tasks
- **A047** `my dog is hairy →` —reports→ `80.0 %`  
  p.12 `[p12-b034]` · • 80% of the time: Replace the word with the [MASK] token, e.g., my dog is hairy →
- **A048** `my dog is hairy → my` —reports→ `10.0 %`  
  p.12 `[p12-b036]` · • 10% of the time: Replace the word with a random word, e.g., my dog is hairy → my
- **A049** `BERT is` —uses→ `BERT is trained on the BooksCorpus (800M words) and Wikipedia (2,500M words) `  
  p.14 `[p14-b006]` · BERT is trained on the BooksCorpus (800M words) and Wikipedia (2,500M words)
- **A050** `BERT` —uses→ `We use a simple approach to extend the SQuAD v1.1 BERT model for this task `  
  p.7 `[p07-b014]` · We use a simple approach to extend the SQuAD v1.1 BERT model for this task
- **A051** `my dog is hairy → my dog` —reports→ `10.0 %`  
  p.12 `[p12-b038]` · • 10% of the time: Keep the word unchanged, e.g., my dog is hairy → my dog
- **A052** `• GPT` —uses→ `• GPT used the same learning rate of 5e-5 for all ﬁne-tuning experiments `  
  p.14 `[p14-b009]` · • GPT used the same learning rate of 5e-5 for all ﬁne-tuning experiments
- **A053** `we only report single-task ﬁne-tuning` —causes→ `14Note that we only report single-task ﬁne-tuning results in this paper `  
  p.15 `[p15-b064]` · 14Note that we only report single-task ﬁne-tuning results in this paper
- **A054** `2013)` —reports→ `SST-2 The Stanford Sentiment Treebank is a binary single-sentence classiﬁcation task consisting of sentences extracted f `  
  p.15 `[p15-b043]` · SST-2 The Stanford Sentiment Treebank is a binary single-sentence classiﬁcation task consisting of sentences extracted from movie reviews with human a
- **A055** `2018)` —reports→ `CoLA The Corpus of Linguistic Acceptability is a binary single-sentence classiﬁcation task, where the goal is to predict `  
  p.15 `[p15-b044]` · CoLA The Corpus of Linguistic Acceptability is a binary single-sentence classiﬁcation task, where the goal is to predict whether an English sentence i
- **A056** `accuracy of predicting the majority class` —reports→ `The GLUE webpage notes that there are issues with the construction of this dataset, 15 and every trained system that’s b `  
  p.15 `[p15-b063]` · The GLUE webpage notes that there are issues with the construction of this dataset, 15 and every trained system that’s been submitted to GLUE has perf
- **A057** `for Computational Linguistics: Human Language Technologies` —reports→ `In Proceedings of the 2016 Conference of the North American Chapter of the Association for Computational Linguistics: Hu `  
  p.10 `[p10-b038]` · In Proceedings of the 2016 Conference of the North American Chapter of the Association for Computational Linguistics: Human Language Technologies
- **A058** `Denmark` —reports→ `In Proceedings of the 2017 Conference on Empirical Methods in Natural Language Processing, pages 670–680, Copenhagen, De `  
  p.10 `[p10-b027]` · In Proceedings of the 2017 Conference on Empirical Methods in Natural Language Processing, pages 670–680, Copenhagen, Denmark
- **A059** `Canada` —reports→ `In Proceedings of the 11th International Workshop on Semantic Evaluation (SemEval-2017), pages 1–14, Vancouver, Canada `  
  p.10 `[p10-b016]` · In Proceedings of the 11th International Workshop on Semantic Evaluation (SemEval-2017), pages 1–14, Vancouver, Canada
- **A060** `pages 384–394` —reports→ `In Proceedings of the 48th Annual Meeting of the Association for Computational Linguistics, ACL ’10, pages 384–394 `  
  p.11 `[p11-b043]` · In Proceedings of the 48th Annual Meeting of the Association for Computational Linguistics, ACL ’10, pages 384–394

## 被规则拒绝（不是断言）

- subordinate_fragment：Unlike recent language representation models (Peters et al., 2018a `[p01-b005]`
- subordinate_fragment：As a result, the pre-trained BERT model can be ﬁnetuned with just one additional output layer to cre `[p01-b005]`
- subordinate_fragment：These include sentence-level tasks such as natural language inference (Bowman et al., 2015 `[p01-b009]`
- subordinate_fragment：For example, in OpenAI GPT, the authors use a left-toright architecture, where every token can only  `[p01-b011]`
- subordinate_fragment：Such restrictions are sub-optimal for sentence-level tasks, and could be very harmful when applying  `[p01-b011]`
- subordinate_fragment：Unlike left-toright language model pre-training, the MLM objective enables the representation to fus `[p02-b001]`
- relation_needs_numeric_object：Pre-trained word embeddings are an integral part of modern NLP systems, offering signiﬁcant improvem `[p02-b008]`
- subordinate_fragment：These approaches have been generalized to coarser granularities, such as sentence embeddings (Kiros  `[p02-b009]`
- subordinate_fragment：When integrating contextual word embeddings with existing task-speciﬁc architectures, ELMo advances  `[p02-b010]`
- subordinate_fragment：As with the feature-based approaches, the ﬁrst works in this direction only pre-trained word embeddi `[p02-b012]`
- subordinate_fragment：due to this advantage, OpenAI GPT (Radford et al., 2018) achieved previously state-of-the-art result `[p02-b013]`
- subordinate_fragment：Because the use of Transformers has become common and our implementation is almost identical to the  `[p03-b036]`
- subordinate_fragment：while the GPT Transformer uses constrained self-attention where every token can only attend to conte `[p03-b039]`
- subordinate_fragment：As shown in Figure 1, we denote input embedding as E, the ﬁnal hidden vector of the special [CLS] to `[p04-b002]`
- subordinate_fragment：although it is often referred to as a Cloze task in the literature (Taylor, 1953) `[p04-b008]`
- subordinate_fragment：In contrast to denoising auto-encoders (Vincent et al., 2008), we only predict the masked words rath `[p04-b008]`
- relation_needs_numeric_object：Although this allows us to obtain a bidirectional pre-trained model, a downside is that we are creat `[p04-b009]`
- subordinate_fragment：If the i-th token is chosen, we replace the i-th token with (1) the [MASK] token 80% of the time (2) `[p04-b009]`
- subordinate_fragment：As we show in Figure 1, C is used for next sentence prediction (NSP).5 Despite its simplicity, we de `[p04-b010]`
- clause_too_long：System MNLI-(m/mm) QQP QNLI SST-2 CoLA STS-B MRPC RTE Average 392k 363k 108k 67k 8.5k 5.7k 3.5k 2.5k `[p06-b001]`
