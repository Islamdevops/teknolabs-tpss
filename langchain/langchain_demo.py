"""
TP3 - LangChain Tutorial with Groq API (No warnings, No DuckDuckGo)
"""

import os
import warnings
warnings.filterwarnings('ignore')  # T7i kol warnings

from pydantic import BaseModel, Field
from typing import List

# ============ 1. SETUP - API KEY ============
# IMPORTANT: Replace with your actual Groq API key
GROQ_API_KEY = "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"  # <-- PUT YOUR API KEY HERE!

os.environ["GROQ_API_KEY"] = GROQ_API_KEY

# ============ 2. IMPORTS ============
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

print("=" * 60)
print("🤖 LANGCHAIN TUTORIAL WITH GROQ API")
print("=" * 60)

# Initialize Groq model
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.3,
    max_tokens=500,
)

print("\n✅ Groq model initialized!")


# ============ 3. MODEL I/O - GENERATE PREDICTIONS ============
print("\n" + "=" * 60)
print("📝 PART 1: MODEL I/O - GENERATE PREDICTIONS")
print("=" * 60)

# Simple prediction
response = llm.invoke("What are the 7 wonders of the world?")
print(f"\nSimple prediction:")
print(f"Response: {response.content[:300]}...")

# With SystemMessage (Pirate personality)
print("\n" + "-" * 40)
print("With SystemMessage (Pirate personality):")
print("-" * 40)

system_message = SystemMessage(
    content="You are a friendly pirate who loves to share knowledge. Always respond in pirate speech, use pirate slang, and include plenty of nautical references. Arr! ☠️🏴‍☠️"
)

question = "What is Python programming?"
messages = [system_message, HumanMessage(content=question)]

response = llm.invoke(messages)
print(f"\nQuestion: {question}")
print(f"\nPirate Response:\n{response.content}")


# ============ 4. PROMPT TEMPLATES ============
print("\n" + "=" * 60)
print("📝 PART 2: PROMPT TEMPLATES")
print("=" * 60)

# Create a prompt template
prompt_template = PromptTemplate.from_template(
    "List {n} cooking/meal titles for {cuisine} cuisine (name only)."
)

# Create a chain
chain = prompt_template | llm

# Test with different inputs
response = chain.invoke({"n": 5, "cuisine": "Tunisian"})
print(f"\nTunisian cuisine:\n{response.content}")

response2 = chain.invoke({"n": 3, "cuisine": "Italian"})
print(f"\nItalian cuisine:\n{response2.content}")

response3 = chain.invoke({"n": 4, "cuisine": "Japanese"})
print(f"\nJapanese cuisine:\n{response3.content}")


# ============ 5. STRUCTURED OUTPUT WITH PYDANTIC ============
print("\n" + "=" * 60)
print("📝 PART 3: STRUCTURED OUTPUT (Pydantic)")
print("=" * 60)

# Define Pydantic model
class Movie(BaseModel):
    title: str = Field(description="The title of the movie.")
    genre: List[str] = Field(description="The genre(s) of the movie.")
    year: int = Field(description="The year the movie was released.")
    rating: float = Field(default=8.0, description="IMDB rating out of 10")

# Create parser
parser = PydanticOutputParser(pydantic_object=Movie)

# Create prompt template with format instructions
prompt_template_text = """
You are a movie recommendation system.

{format_instructions}

Recommend a movie based on this query: {query}

Return ONLY valid JSON, no other text.
"""

format_instructions = parser.get_format_instructions()
prompt_template = PromptTemplate(
    template=prompt_template_text,
    input_variables=["query"],
    partial_variables={"format_instructions": format_instructions},
)

# Test structured output
print("\nGetting structured output...")
queries = [
    "A 90s action movie with Nicolas Cage",
    "A sci-fi movie from 2010 about space",
    "An animated Disney movie from the 90s"
]

for q in queries:
    print(f"\nQuery: {q}")
    prompt = prompt_template.format(query=q)
    response = llm.invoke(prompt)
    print(f"Response: {response.content[:200]}...")


# ============ 6. SIMPLE CALCULATOR CHAIN ============
print("\n" + "=" * 60)
print("🧮 PART 4: CALCULATOR CHAIN (No external API)")
print("=" * 60)

# Create a prompt for math problems
math_prompt = PromptTemplate.from_template(
    """You are a math assistant. Solve the following problem step by step.

Problem: {problem}

Solution:"""
)

math_chain = math_prompt | llm

math_problems = [
    "If a train travels 120 km in 2 hours, what is its speed in km/h?",
    "What is 15% of 200?",
    "If I buy 3 items at $25 each, how much do I pay?"
]

print("\nSolving math problems:")
for problem in math_problems:
    print(f"\n📐 Problem: {problem}")
    response = math_chain.invoke({"problem": problem})
    print(f"✅ Solution: {response.content}")


# ============ 7. RAG (Retrieval Augmented Generation) ============
print("\n" + "=" * 60)
print("📚 PART 5: RAG (Retrieval Augmented Generation)")
print("=" * 60)

# Knowledge base
knowledge_base = """
PYTHON: Python is a high-level programming language created by Guido van Rossum in 1991. It is known for its simplicity and readability.
FASTAPI: FastAPI is a modern web framework for building APIs with Python. It uses Pydantic for data validation and is very fast.
LANGCHAIN: LangChain is a framework for developing applications powered by language models. It provides tools for building chains, agents, and RAG.
GROQ: Groq is a company that provides fast AI inference. They offer free API access to models like Llama 3.
"""

# RAG prompt
rag_prompt = PromptTemplate.from_template(
    """Use the following knowledge base to answer the question.
    If the answer is not in the knowledge base, say "I don't know".

Knowledge Base:
{knowledge_base}

Question: {question}

Answer:"""
)

rag_chain = rag_prompt | llm

# Test RAG
questions = [
    "Who created Python?",
    "What is FastAPI used for?",
    "What is LangChain?",
    "What is the capital of Tunisia?"  # Not in knowledge base
]

print("\nTesting RAG (answering from knowledge base):")
for q in questions:
    response = rag_chain.invoke({"knowledge_base": knowledge_base, "question": q})
    print(f"\n❓ Question: {q}")
    print(f"💬 Answer: {response.content}")


# ============ 8. MEMORY MODULE (Chat History) ============
print("\n" + "=" * 60)
print("🧠 PART 6: MEMORY MODULE (Chat History)")
print("=" * 60)

from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain

# Initialize memory
memory = ConversationBufferMemory()
conversation = ConversationChain(
    llm=llm,
    memory=memory,
    verbose=False
)

print("\nStarting conversation with memory...")

# First message
response1 = conversation.predict(input="Hi! My name is Ahmed, I'm from Tunisia.")
print(f"User: Hi! My name is Ahmed, I'm from Tunisia.")
print(f"AI: {response1}")

# Second message - should remember name
response2 = conversation.predict(input="What's my name and where am I from?")
print(f"\nUser: What's my name and where am I from?")
print(f"AI: {response2}")

# Third message
response3 = conversation.predict(input="Recommend a traditional dish from my country.")
print(f"\nUser: Recommend a traditional dish from my country.")
print(f"AI: {response3}")


# ============ 9. SUMMARY ============
print("\n" + "=" * 60)
print("✅ LANGCHAIN TUTORIAL COMPLETED SUCCESSFULLY!")
print("=" * 60)
print("\n📚 What we learned in this TP3:")
print("   ✅ 1. Model I/O - Generate predictions with Groq LLM")
print("   ✅ 2. SystemMessage & HumanMessage - Customize AI personality")
print("   ✅ 3. Prompt Templates - Dynamic prompts with variables")
print("   ✅ 4. Structured Output - Parse LLM output to Pydantic models")
print("   ✅ 5. Calculator Chain - Solve math problems")
print("   ✅ 6. RAG - Retrieval Augmented Generation from knowledge base")
print("   ✅ 7. Memory Module - Chat history management")
print("\n🎓 TP3 COMPLETE!")