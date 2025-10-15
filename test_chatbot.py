"""
Test the database-driven chatbot
"""

from nlp_chatbot import nlp_chatbot

print("=" * 60)
print("TESTING DATABASE-DRIVEN CHATBOT")
print("=" * 60)

test_queries = [
    "How many candidates are there?",
    "Show me all exams",
    "What's the average score?",
    "Top 5 performers",
    "Pass rate",
    "System stats",
]

for query in test_queries:
    print(f"\n{'=' * 60}")
    print(f"USER: {query}")
    print(f"{'=' * 60}")
    
    try:
        response = nlp_chatbot.generate_response(query)
        print(f"BOT: {response}")
    except Exception as e:
        print(f"❌ ERROR: {e}")

print(f"\n{'=' * 60}")
print("TEST COMPLETE!")
print("=" * 60)
