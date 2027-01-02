from app.agent import agent
from app.context import Location

location = Location(26.15468, 91.7814, 1000)
config = {"configurable": {"thread_id": "test-1"}, "recursion_limit": 20}
messages = []

for question in ["Is this good for a family to live?",
                 "How long is the walk to the nearest hospital?"]:
    result = agent.invoke(
        {"messages": [{"role": "user", "content": question}]},
        config=config, context=location,
    )
    new = result["messages"][len(messages):]
    messages = result["messages"]
    print("\nQ:", question)
    print("Tools:", [m.name for m in new if m.type == "tool"])
    print("A:", messages[-1].text)