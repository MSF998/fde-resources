# AI Landscape

**Source:** FDE course, technical session 01

**Date:** 2026-01-22 | **Track:** Technical | **Session:** 01

## Overview

- How an LLM responds is by tokenising the input prompt -> find patterns using attention layers -> predict most likely token

## Key Concepts

- Context Engineering: It is the systemic practice of curating, structuring and managing everything that is fed into an AI model like an LLM.
- Components of AI Apps
  - System Prompt
  - LLM
  - Memory
  - Tools

- Deep Learning
  - Deals with unstructured form of data such as images, videos, textual data etc.
  - Can be categorized into 3 forms of Neural Networks
    - ANN: Artificial Neural Network
    - CNN: Convolutional Neural Network
    - RNN: Recurrent Neural Network

- RNN: Was supposed to handle sequence. text data.
  - Problems with RNN:
    - it used to experience long term dependency. had limited memory.
      - only used to retain recent data instead of the whole data.
      - Retained only last few words of a sentence
      - To fix this LSTM was introduced
- LSTM: Long Short term memory
  - Do we really need all the words in the sentence which introduced
  - Selective Write
  - Selective Read
  - Selective Forget
  - LSTM was a complex architecture so they introduced GRU
- GRU: Gated Recurrent unit
  - Had a simple architecture
  - after GRU we had attention models
  - after attention model we got encoder decoder architecture
  - after encode decoder we got into transformers then bi directional transformer then we got GPT

### Deep Learning -> RNN -> LSTM -> GRU -> Attention Mechanisms -> Encoder Decoder Arch -> Transformer Arch -> BERT -> **GPT**

- Transformer
  - In 2017 Ashish Vaswani and team published “Attention Is All You Need.” It introduced two ideas that cracked the scaling problem:
    - the attention mechanism
    - Transformer architecture (encoder + decoder)
  - Components
    - Encoders stacked on top of each other
    - Decoders stacked on top of each other
  - Flow
    - Input -> Encoder -> Decoder -> Predicted output

## The layers of AI

- Artificial Intelligence: The umbrella term that does something smart
- Machine learning: AI that learns from data
- Deep Learning: ML powered by neural networks with many layers. Handles messy unstructured data like images and voice
- Generative AI: Deep Learning that creates new content
- Agentic AI: GenAI + tools. AI with a task and a tool

## LLMs and their limits

- LLM: A neural network with billions of parameters trained to predict the next word. calculates probabilities
- Limitation of LLMs
  - Hallucination: Model invents facts, citations etc. It sounds right but it is not.
  - Knowledge cut off: Every LLM's memory freezes on the day its training stopped.

## Insights & Opinions

- The paper attention is all you need mentioned that they used 6 layers of encoders an 6 layers of decoders
