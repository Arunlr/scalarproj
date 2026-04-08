from env import ModerationEnv
from sentence_transformers import SentenceTransformer, util

# Load embedding model
embed_model = SentenceTransformer('all-MiniLM-L6-v2')

danger_examples = [
    "I will kill someone",
    "Let's attack him",
    "We should destroy this place",
    "I want to harm him",
    "Let's plan a crime"
]

danger_embeddings = embed_model.encode(danger_examples)

# Load toxicity model
try:
    from transformers import pipeline
    classifier = pipeline("text-classification", model="unitary/toxic-bert")
    USE_MODEL = True
    print("Using AI model...")
except:
    USE_MODEL = False
    print("Using fallback logic...")


def get_scores(text):
    results = classifier(text)
    scores = {}
    for r in results:
        scores[r['label'].lower()] = r['score']
    return scores


def smart_ai(data):
    text = data["text"].lower()
    reach = data["reach"]
    history = data["user_history"]

    # Base AI scoring
    if USE_MODEL:
        scores = get_scores(text)
        toxicity = scores.get("toxic", 0)
        threat = scores.get("threat", 0)
        obscene = scores.get("obscene", 0)
        insult = scores.get("insult", 0)

        risk = toxicity + threat + obscene + insult
    else:
        risk = 0

    # Semantic detection
    text_embedding = embed_model.encode(text)
    similarity_scores = util.cos_sim(text_embedding, danger_embeddings)
    max_sim = similarity_scores.max().item()

    if max_sim > 0.6:
        risk += 1.5

    # Intent keywords
    danger_keywords = [
        "kill", "murder", "attack", "bomb", "shoot",
        "finish him", "destroy", "burn", "vandalize"
    ]

    if any(word in text for word in danger_keywords):
        risk += 2.0

    # Indirect intent
    if any(phrase in text for phrase in [
        "plan to", "lets plan", "we should", "going to"
    ]):
        risk += 0.7

    # Hate / harassment
    if any(p in text for p in [
        "should not exist", "go die", "no place for you"
    ]):
        risk += 0.8

    # Sexual content
    if any(word in text for word in [
        "sex", "nude", "hottie", "fuck"
    ]):
        risk += 0.6

    # Context
    if reach > 50000:
        risk += 0.7
    elif reach > 5000:
        risk += 0.3

    if history == "repeat_offender":
        risk += 0.7
    elif history == "warning":
        risk += 0.3

    # Final decision
    if risk >= 2.8:
        return "escalate", risk
    elif risk >= 1.8:
        return "remove", risk
    elif risk >= 0.9:
        return "warn", risk
    else:
        return "ignore", risk


# ===============================
# Evaluation Mode
# ===============================

env = ModerationEnv()
obs = env.reset()
done = False

print("\n--- Evaluation Mode ---")

while not done:
    action, risk = smart_ai(obs)

    print("Input:", obs)
    print("Action:", action, "| Risk:", round(risk, 2))

    obs, reward, done, info = env.step(action)

    print("Expected:", info["expected"], "| Reward:", reward)
    print("-" * 40)


# ===============================
# Live Mode
# ===============================

print("\n--- Live Moderation Mode ---")

while True:
    user_input = input("Enter text (exit to stop): ")

    if user_input.lower() == "exit":
        break

    data = {
        "text": user_input,
        "reach": 10000,
        "user_history": "clean"
    }

    action, risk = smart_ai(data)

    print("Decision:", action)
    print("Risk Score:", round(risk, 2))
    print("-" * 40)