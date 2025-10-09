# PTRE Dataset

This repository provides the **PTRE dataset**, introduced in the work  
*A Topic-Driven Mixture of Experts with low-Rank Adaption for Multi-Trait Scoring of Teachers’ Reflective Essays*.

The dataset is designed for **multi-trait scoring of Chinese pre-service teachers’ reflective essays**, annotated with **4 content-oriented traits**.

---

## Dataset Fields

- **ID**  
  Unique identity for each essay.

- **Essay**  
  Original reflective essay written by the pre-service teachers.

- **Major**  
  The academic major of the pre-service teacher, including:  
  *Chinese Language and Literature, English, Mathematics, History, Ideological and Political Education, Computer Science, Educational Technology, Chemistry, Music and Arts.*

- **Scores**  
  Binary scores (0/1) recorded at the level of **observation point questions**, with aggregated total scores for each trait.   
  - Example:  
    - `TE-1`: Score of the first observation point for the TE trait  
    - `TE`: Total score for TE (sum of all TE-related observation point scores)

- **Supporting Sentences**  
  Partial sentences annotated at the level of observation point questions, stored as lists.  
  - File: `raw_data/1-1820（对应文本）.csv`  
  - Example:  
    - `TE-1`: Sentences supporting the first observation point of TE

---

## Data Splits

We also provide **training**, **validation**, and **test** sets in:

The dataset is available in multiple formats:

- **CSV format** for structured data
- **JSON formats** for LLM instruction fine-tuning:  
  - `sequence template` format  
  - `multi-turn template` format  
These can be directly used for instruction fine-tuning of LLMs.
- And we also provide two **Python scripts** for data preprocessing of prompt generation.
