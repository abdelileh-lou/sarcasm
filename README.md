# Algerian Darija Sarcasm Detection System

An NLP-based system for detecting and analyzing sarcasm and irony in Arabic texts, with a particular focus on Algerian Darija and Modern Standard Arabic (Fusha).

## Overview

Sarcasm and irony are challenging Natural Language Processing (NLP) tasks because the intended meaning of a sentence can differ significantly from its literal meaning.

This challenge becomes even more complex when processing Arabic dialects, particularly Algerian Darija, which contains dialect-specific expressions, informal language, and linguistic variations.

This project aims to develop an intelligent system capable of identifying sarcastic and ironic expressions in Arabic text using Machine Learning and Deep Learning approaches.

The system includes models for Algerian Darija and Modern Standard Arabic, alongside an application interface for testing and analyzing textual inputs.

## Project Objectives

- Develop an NLP-based system for Arabic sarcasm and irony detection.
- Focus on the linguistic characteristics of Algerian Darija.
- Support Arabic text processing, including Modern Standard Arabic (Fusha).
- Explore Machine Learning and Deep Learning approaches for text classification.
- Identify sarcastic expressions and distinguish them from non-sarcastic text.
- Integrate trained models into an application for interactive testing.

## Supported Languages

The project focuses on two Arabic language varieties.

### 1. Algerian Darija

Algerian Darija is the primary focus of the project.

It presents specific NLP challenges due to:
- Informal vocabulary and dialect-specific expressions.
- Variations in spelling and writing styles.
- Context-dependent expressions.
- The use of irony and indirect meanings.
- Mixtures of Arabic, French, and other linguistic expressions.

### 2. Modern Standard Arabic (Fusha)

The project also includes a model directory dedicated to Modern Standard Arabic.

This extends the scope of the system beyond Algerian dialectal expressions to include more standardized Arabic text.

## System Components

The repository is organized around the following components:

### 1. Darija Models

The repository contains two directories dedicated to Algerian Darija models:

- `darija_model/`
- `darija_model1/`

These directories contain model-related files used for Darija text processing and sarcasm detection.

### 2. Fusha Model

The `fusha_model/` directory contains model-related files associated with Modern Standard Arabic.

### 3. Application

The `project/` directory contains the application implementation that integrates the project components.

The application provides an interface for interacting with the sarcasm detection system and testing text inputs.

### 4. Testing Examples

The `testproject.txt` file contains Arabic text examples that can be used to test the system.

Examples include dialectal and standard Arabic expressions involving irony, sarcasm, and ordinary statements.

## Methodology

The project addresses sarcasm detection as a Natural Language Processing and text classification problem.

The general workflow involves:

1. **Text Input:** Receive an Arabic text or sentence.
2. **Text Processing:** Prepare the input for the appropriate language model.
3. **Model Selection:** Use the corresponding model for Darija or Fusha.
4. **Text Classification:** Analyze the input to identify sarcastic or non-sarcastic expressions.
5. **Prediction:** Return the model's classification through the application.

## Example Inputs

The following examples illustrate the types of expressions used for testing.

**Algerian Darija**

| Text | Linguistic intention |
|---|---|
| اخلاقك عالمية ناس كامل راهي تشكي منك | Sarcastic expression |
| الحفل منظم بزاف غير ما جاش حتى واحد | Sarcastic expression |
| الشرح واضح بزاف حتى ما فهمت والو | Sarcastic expression |

**Modern Standard Arabic (Fusha)**

| Text | Linguistic intention |
|---|---|
| طبعا الحكومة دائما تهتم بالمواطن | Potentially sarcastic |
| أكيد أنا أحب الانتظار لساعات | Sarcastic expression |
| أنا سعيد جدا اليوم | Ordinary expression, depending on context |

*Note: These are illustrative examples, not verified model predictions. Sarcasm can depend on context and intended meaning.*

## Technologies

The project is based on the following technical areas:

- **Python** – Main programming language.
- **Natural Language Processing (NLP)** – Arabic text analysis and processing.
- **Machine Learning** – Text classification.
- **Deep Learning** – Neural approaches to text understanding.
- **Arabic Language Processing** – Handling dialectal and standard Arabic expressions.

## Repository Structure

```text
sarcasm/
│
├── darija_model/
│
├── darija_model1/
│
├── fusha_model/
│   └── output/
│
├── project/
│
├── testproject.txt
│
├── .gitattributes
│
└── README.md
```

## Installation and Usage

### 1. Clone the repository

```bash
git clone https://github.com/abdelileh-lou/sarcasm.git

cd sarcasm
```

### 2. Explore the project

The repository contains the model directories and application implementation.

```text
darija_model/
darija_model1/
fusha_model/
project/
```

### 3. Run the application

The application entry point and required dependencies are located in the `project/` directory.

Refer to the application files for the appropriate installation and execution instructions.

## Key Challenges

- Detecting sarcasm when the literal meaning differs from the intended meaning.
- Processing Algerian Darija, which has limited standardized NLP resources.
- Handling dialectal vocabulary and different writing conventions.
- Distinguishing genuine positive or negative statements from ironic expressions.
- Processing context-dependent Arabic expressions.

## Future Improvements

Potential directions for further development include:

- Improving contextual understanding of Algerian Darija.
- Exploring transformer-based Arabic language models.
- Expanding the available dialectal datasets.
- Evaluating model performance using precision, recall, F1-score, and confusion matrices.
- Improving the handling of mixed Arabic, French, and Arabizi text.
- Extending the system to additional Arabic dialects.

## Author

**Abdelileh Louhichi**

- GitHub: https://github.com/abdelileh-lou
- LinkedIn: https://www.linkedin.com/in/abdelileh-louhichi/

## Conclusion

This project explores the application of Natural Language Processing and Machine Learning to sarcasm and irony detection in Arabic text.

By focusing on Algerian Darija while also including Modern Standard Arabic, the system addresses some of the challenges associated with processing dialectal and context-dependent Arabic expressions.

The project demonstrates the application of NLP techniques to a challenging language understanding task and provides a foundation for further research in Arabic text classification and dialect-aware language processing.
