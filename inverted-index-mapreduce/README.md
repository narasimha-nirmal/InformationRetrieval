# Inverted Index Construction with MapReduce

Builds unigram and bigram inverted indices over a corpus of legal documents using the Hadoop MapReduce framework.

## Overview

Two MapReduce jobs produce term-level posting lists of the form `term → docID:count docID:count ...`:

- **UnigramIndexing**: Indexes every word in the corpus
- **BigramIndexing**: Indexes a selected set of two-word phrases

## Project Structure

```
inverted-index-mapreduce/
├── data/
│   ├── fulldata/              # 70 legal documents (tab-separated: docID\ttext)
│   └── devdata/               # 5 smaller documents for development/testing
├── ShortData/                 # Compact subset for quick iteration
└── Submission/
    ├── UnigramIndexing.java   # Unigram MapReduce job
    ├── BigramIndexing.java    # Bigram MapReduce job
    ├── unigram_index.txt      # Generated unigram inverted index
    ├── selected_bigram_index.txt  # Generated bigram inverted index
    ├── UnigramOPScreenshot.png    # Job output screenshot
    └── BigramOPScreenshot.png     # Job output screenshot
```

## Input Format

Each document is a single tab-separated line:
```
<docID>\t<document text>
```

Example document IDs: `5722018435` through `5722018508` (70 legal/healthcare policy documents)

## MapReduce Design

### Unigram Indexing

**Mapper**
- Tokenizes text to lowercase alphabetic words
- Emits `(word, docID:count)` pairs per document

**Reducer**
- Aggregates counts per `(word, docID)` across all mappers
- Emits `word\tdocID1:count1 docID2:count2 ...`

### Bigram Indexing

Indexes only these specific phrases:
- `computer science`
- `information retrieval`
- `power politics`
- `los angeles`
- `bruce willis`

**Mapper** emits `(word1_word2, docID:count)` for matching bigrams.
**Reducer** aggregates and outputs `word1 word2\tdocID1:count1 ...`

## How to Run

### Prerequisites

- Java 8+
- Apache Hadoop installed and configured

### Compile

```bash
javac -classpath $(hadoop classpath) UnigramIndexing.java
jar cf unigram.jar UnigramIndexing*.class

javac -classpath $(hadoop classpath) BigramIndexing.java
jar cf bigram.jar BigramIndexing*.class
```

### Run on Hadoop

```bash
# Unigram index
hadoop jar unigram.jar UnigramIndexing /path/to/input /path/to/unigram_output

# Bigram index
hadoop jar bigram.jar BigramIndexing /path/to/input /path/to/bigram_output
```

## Output Format

```
term    docID1:count1 docID2:count2 docID3:count3
```

Example:
```
california    5722018435:12 5722018441:7 5722018460:3
information retrieval    5722018436:2 5722018490:1
```
