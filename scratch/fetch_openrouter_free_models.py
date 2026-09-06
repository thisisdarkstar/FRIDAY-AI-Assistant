import requests
import json

def fetch_free_models():
    url = "https://openrouter.ai/api/v1/models"
    resp = requests.get(url, timeout=10)
    if resp.status_code != 200:
        print(f"Error fetching models: {resp.status_code}")
        return []

    data = resp.json().get("data", [])
    free_models = []

    for m in data:
        model_id = m.get("id", "")
        pricing = m.get("pricing", {})
        prompt_cost = float(pricing.get("prompt", -1) or 0)
        completion_cost = float(pricing.get("completion", -1) or 0)
        
        # Check if model has :free suffix or 0 cost
        if model_id.endswith(":free") or (prompt_cost == 0 and completion_cost == 0):
            context_length = m.get("context_length", 0)
            free_models.append({
                "id": model_id,
                "name": m.get("name", model_id),
                "context_length": context_length,
                "description": m.get("description", "")[:100]
            })

    print(f"Total Free Models on OpenRouter: {len(free_models)}\n")
    for idx, fm in enumerate(free_models, 1):
        print(f"{idx:<2}. {fm['id']:<45} | Context: {fm['context_length']} tokens | {fm['name']}")

    return free_models

if __name__ == "__main__":
    fetch_free_models()
