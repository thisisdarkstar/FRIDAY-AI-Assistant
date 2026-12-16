---
name: memory_and_recall
description: Store explicit personal facts with remember_fact, query saved memories and past discussions with recall_memory, or remove facts with forget_memory.
triggers:
  - remember that
  - save to memory
  - what do you remember
  - do you remember
  - search memory
  - recall
  - forget that
tools:
  - remember_fact
  - recall_memory
  - forget_memory
  - add_learned_rule
  - list_learned_rules
escalate: false
---

1. Use `remember_fact(fact=..., category=...)` when the user asks you to remember a specific fact, detail, contact note, or preference (NOT for reminders with times, which use `set_reminder`, and NOT for standing behavior rules, which use `add_learned_rule`).
2. Use `recall_memory(query=...)` when the user asks what you remember about a topic, fact, or past conversation.
3. Use `forget_memory(query=...)` when the user explicitly asks you to forget or delete a stored fact.
4. Keep replies concise and state only facts verified by the tool output.
