"""
Module 2 — Billing Dispute Knowledge Assistant (BMAD Decision: RAG).

Combines Module 1's deterministic billing_service (for exact figures) with
ChromaDB-retrieved policy context (for explanations) — never letting
retrieved text stand in for a real account figure, and never letting the
structured API stand in for a policy explanation.
"""

import os
from dotenv import load_dotenv
from services.billing_service import get_bill_for_customer

load_dotenv()

STORE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "vector_store", "chroma")


def retrieve_policy_context(question, k=3):
    import chromadb
    client = chromadb.PersistentClient(path=STORE_PATH)
    collection = client.get_or_create_collection("billing_policy")
    results = collection.query(query_texts=[question], n_results=k)
    return "\n".join(results["documents"][0]) if results["documents"] else ""


def answer_billing_question(customer_id, question):
    """
    RAG per Case Study 1's Module 2 BMAD decision: retrieval grounds the
    explanation, Module 1's deterministic service grounds any exact figure.
    """
    policy_context = retrieve_policy_context(question)
    bill = get_bill_for_customer(customer_id)

    if not policy_context and not bill:
        return "I don't have enough information to answer this — routing to a human agent."

    from openai import OpenAI
    client = OpenAI()

    system_prompt = (
        "You are a telecom billing assistant. Use the policy context for explanations "
        "and the customer's real bill data for any exact figures. Never invent a number "
        "that isn't in the bill data below. If neither source answers the question, say "
        "the information is not available — do not guess."
        f"\n\nPolicy context:\n{policy_context}"
        f"\n\nCustomer bill data (structured, from billing_service):\n{bill}"
    )
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question},
        ],
    )
    return response.choices[0].message.content


if __name__ == "__main__":
    print(answer_billing_question("1042", "Why was I charged a late fee this month?"))
