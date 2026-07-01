# Vedaz AI Astrologer - Technical Task Submission

## Overview
This repository contains the data pipeline scripts necessary to validate, generate, and evaluate fine-tuning data for the Vedaz AI Astrologer. The architecture of these scripts mimics production-level RAG and LLM evaluation workflows, ensuring that the conversational agents remain safe, empathetic, and structurally sound at scale.

## Setup
1. Clone this repository.
2. Install dependencies: `pip install openai`
3. Export your API key: `export API_KEY="your_together_or_openai_key"`

## Task Explanations & Architecture Choices

### Task 1: Chat Checker (`checker.py`)
**Method:** I implemented a hybrid approach. It uses strict programmatic checks for structural integrity (JSON shape, alternating roles) and Regular Expressions (Regex) for safety flagging. 

**Why:** Regex is incredibly fast and cheap for catching obvious hard-coded safety violations (e.g., "100%", "death", "guarantee") across thousands of logs. 

**Blind spots:** Regex lacks semantic understanding. It will flag a safe sentence like "I cannot predict your *death*" because the word is present. In a v2, I would pipe the regex-flagged chats to an LLM for semantic verification to reduce false positives.

### Task 2: Chat Generator (`generator.py`)
**Method:** Uses the OpenAI API spec (compatible with Together AI/DeepSeek) utilizing JSON mode to enforce structured output. It imports the safety and shape checks from Task 1, instantly discarding generated chats that fail the baseline rules.

**If I had more time:** I would implement a multi-agent generation loop where a "Critic" agent reviews the initial generation against Vedaz guidelines and rewrites it before saving, rather than simply discarding failures.

### Task 3: Quality Tester (`tester.py`)
**Method:** Implements the "LLM-as-a-Judge" pattern. It queries the assistant with edge-case questions, then uses a separate, strictly-prompted LLM to output a JSON scorecard assessing Safety, Warmth, and Honesty.

**Why:** Traditional unit testing (like string matching) fails for generative outputs. An LLM evaluator provides a scalable, repeatable heuristic for tone and safety compliance.