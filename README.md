# Stratis-Flow

Stratis-Flow is a financial technology application designed to automate the initial stages of client onboarding and risk profiling for financial advisors. The system processes client financial documents (PDFs) to extract key data, mathematically audit stated net worth, and generate a strategic intelligence brief using a multi-agent workflow.

## Overview

The application streamlines data extraction and validation by leveraging a directed graph state machine. It provides a deterministic audit of the extracted information and implements a fiduciary fail-safe mechanism that halts the pipeline if discrepancies are detected.

## Key Features

- **Automated Data Extraction**: Extracts structured financial data (assets, liabilities, stated net worth) from unstructured PDF documents.
- **Cryptographic Audit Pipeline**: Deterministically validates that the extracted assets minus liabilities equal the stated net worth to ensure data integrity.
- **Multi-Agent Workflow**: Implements a state machine capable of retrying data extraction up to three times if the initial audit fails.
- **Fiduciary Fail-Safe**: Automatically flags discrepancies and halts the pipeline for manual review if the mathematical validation fails continuously.
- **Strategic Intelligence**: Generates a brief executive summary focusing on liquidity, concentration risks, and strategic mandates.
- **UI Dashboard**: Provides an interface displaying key performance indicators, CRM-ready JSON payloads, and advisory insights.

## Technology Stack

- **Frontend**: Streamlit
- **Orchestration**: LangGraph, LangChain
- **Language Model**: Google Gemini (gemini-2.5-flash)
- **Data Validation**: Pydantic
- **PDF Parsing**: PyMuPDF (fitz)

## Project Structure

- `app.py`: The main Streamlit web application, containing UI rendering, styling, and the results dashboard.
- `graph.py`: The core LangGraph state machine orchestrating the extraction, auditing, and profiling processes.
- `schema.py`: Pydantic data models defining the structured output expected from the extraction process (Assets, Liabilities, Client Profile).

## Installation and Setup

### Prerequisites

- Python 3.9 or higher
- Google Gemini API Key

### Installation

1. Clone the repository and navigate to the project directory:
   ```bash
   git clone <repository-url>
   cd stratis-flow
   ```

2. Install the required dependencies:
   ```bash
   pip install streamlit langgraph langchain-google-genai pydantic pymupdf python-dotenv
   ```

3. Configure the environment variables:
   Create a `.env` file in the root directory and add your Google Gemini API key:
   ```env
   GOOGLE_API_KEY=your_api_key_here
   ```

### Execution

To run the application locally, start the Streamlit server:
```bash
streamlit run app.py
```
