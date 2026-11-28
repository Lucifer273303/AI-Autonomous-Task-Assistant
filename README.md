
---
title: AI Autonomous Task Assistant
emoji: 🤖
colorFrom: blue
colorTo: purple
sdk: static
models:
  - Qwen/Qwen2.5-3B-Instruct
---

# AI Autonomous Task Assistant

An open-source AI automation assistant built using Python.

## Features
- Natural language task understanding
- AI-powered task planning
- Step-by-step execution management
- Approval-based task execution
- Local AI inference

## Technology Stack
- Hugging Face Hub
- Qwen 2.5 Instruct
- Python
- Ollama
- Gradio

## Running Locally

Install Ollama and Python, then run:

    ollama pull qwen2.5:3b
    pip install -r requirements.txt
    python app.py

The application runs locally at http://127.0.0.1:7860.

## Model Reference
Qwen 2.5 3B Instruct:
https://huggingface.co/Qwen/Qwen2.5-3B-Instruct

## Project Status
Prototype – task planning and approval workflow implemented.
