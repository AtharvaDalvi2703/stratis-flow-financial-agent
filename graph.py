import os
import fitz
from dotenv import load_dotenv
from typing import TypedDict, Optional
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI
from schema import ClientProfile

load_dotenv()

class AgentState(TypedDict):
    raw_text: str
    extracted_profile: Optional[ClientProfile]
    validation_error: str
    retry_count: int
    human_review_required: bool
    strategic_brief: str  # NEW: Added memory for the strategic brief

# Core LLM Initialization
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
extractor = llm.with_structured_output(ClientProfile)

def parse_pdf(file_path: str) -> str:
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        text += page.get_text()
    return text

def extractor_node(state: AgentState):
    # THE FIX: We explicitly tell it not to cheat on the math
    prompt = f"Extract financial data accurately. NEVER alter stated numbers to fix math.\nText:\n{state['raw_text']}"
    if state.get("validation_error"):
        prompt += f"\nFix this error: {state['validation_error']}"
    
    profile = extractor.invoke(prompt)
    return {"extracted_profile": profile}

def auditor_node(state: AgentState):
    profile = state["extracted_profile"]
    assets_sum = sum(a.value for a in profile.assets)
    liabilities_sum = sum(l.amount for l in profile.liabilities)
    calc_nw = assets_sum - liabilities_sum
    
    if calc_nw == profile.stated_net_worth:
        return {"validation_error": "", "human_review_required": False}
    
    new_count = state.get("retry_count", 0) + 1
    err = f"Calculated NW is {calc_nw}, but stated is {profile.stated_net_worth}."
    
    if new_count >= 3:
        return {"validation_error": err, "retry_count": new_count, "human_review_required": True}
    
    return {"validation_error": err, "retry_count": new_count}

# NEW: The Strategic Intelligence Node
def profiler_node(state: AgentState):
    profile = state["extracted_profile"]
    
    prompt = f"""
    You are a cutthroat, elite private wealth strategist at a top-tier firm. 
    Analyze this verified client data:
    {profile.model_dump_json(indent=2)}
    
    Write a highly analytical, 3-bullet-point executive brief. Use bolding for the headers.
    Do not use introductory filler. Get straight to the point.
    
    Format exactly like this:
    * **Liquidity & Leverage:** (Assess their cash vs. debt ratio)
    * **Concentration Risk:** (Identify dangerous over-exposures)
    * **Strategic Mandate:** (One aggressive, actionable step the advisor must take on the next call)
    """
    
    response = llm.invoke(prompt)
    return {"strategic_brief": response.content}

def route_after_audit(state: AgentState):
    if state["human_review_required"]:
        return END
    if state["validation_error"]:
        return "extractor_node"
    return "profiler_node"  # NEW: Route to the Profiler instead of ending if valid

# Build the Graph
workflow = StateGraph(AgentState)
workflow.add_node("extractor_node", extractor_node)
workflow.add_node("auditor_node", auditor_node)
workflow.add_node("profiler_node", profiler_node)  

workflow.add_edge(START, "extractor_node")
workflow.add_edge("extractor_node", "auditor_node")
workflow.add_conditional_edges("auditor_node", route_after_audit)
workflow.add_edge("profiler_node", END)  

app_graph = workflow.compile()

if __name__ == "__main__":
    # Updated mock text with PERFECT math (150k + 50k - 40k = 160k)
    mock_raw_text = """
    Client Profile summary for Justin Mason.
    Assets:
    - Vanguard S&P 500 Index Fund: $150,000
    - Local Bank Checking Account: $50,000
    Liabilities:
    - Federal Student Loan: $40,000
    Calculated Stated Net Worth: $160,000
    """
    
    initial_state = {
        "raw_text": mock_raw_text,
        "extracted_profile": None,
        "validation_error": "",
        "retry_count": 0,
        "human_review_required": False,
        "strategic_brief": "" 
    }

    print("Executing Graph Engine...")
    final_state = app_graph.invoke(initial_state)

    print("\n--- PIPELINE EXECUTION COMPLETE ---")
    if final_state["human_review_required"]:
        print("🚨 Extraction Failed: Human Review Required.")
    else:
        print("✅ Data Extracted and Validated successfully.")
        print("\n--- STRATEGIC ADVISORY BRIEF ---")
        print(final_state["strategic_brief"])