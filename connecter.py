import json
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Load database
with open('database.JSON', 'r') as f:
    data = json.load(f)

sayings = [s['text'] for s in data['sayings']]
meanings = {s['text']: s['meaning'] for s in data['sayings']}

# Vectorize sayings using TF-IDF
vectorizer = TfidfVectorizer()
vectors = vectorizer.fit_transform(sayings)

def complete_sentence(user_input):
    global sayings, meanings, vectors
    # Vectorize user input
    user_vec = vectorizer.transform([user_input])
    # Compute similarities
    similarities = cosine_similarity(user_vec, vectors)[0]
    # Get top 3 matches
    sorted_indices = similarities.argsort()[::-1]
    top_indices = sorted_indices[:3]
    top_scores = similarities[top_indices]

    # Threshold for match
    threshold = 0.3
    if top_scores[0] > threshold:
        # Check if unique
        if len(top_scores) == 1 or top_scores[1] < threshold or (top_scores[0] - top_scores[1]) > 0.2:
            # Unique match
            saying = sayings[top_indices[0]]
            if saying.lower().startswith(user_input.lower()):
                completion = saying[len(user_input):].strip()
                return f"Completed sentence: {user_input}{completion}", saying
            else:
                return f"Best match: {saying}", saying
        else:
            # Multiple matches, ask user to choose
            options = [sayings[i] for i in top_indices if similarities[i] > threshold]
            print("Multiple possible completions found:")
            for i, opt in enumerate(options):
                print(f"{i+1}: {opt}")
            try:
                choice = int(input("Choose one (number): ")) - 1
                if 0 <= choice < len(options):
                    saying = options[choice]
                    if saying.lower().startswith(user_input.lower()):
                        completion = saying[len(user_input):].strip()
                        return f"Completed sentence: {user_input}{completion}", saying
                    else:
                        return f"Selected: {saying}", saying
                else:
                    return "Invalid choice.", None
            except ValueError:
                return "Invalid input.", None
    else:
        # No match, ask for new saying
        print("No matching saying found. Please provide a new saying and its meaning.")
        new_text = input("Full saying: ")
        new_meaning = input("Meaning: ")
        # Add to database
        data['sayings'].append({"text": new_text, "meaning": new_meaning})
        with open('database.JSON', 'w') as f:
            json.dump(data, f, indent=2)
        # Update vectors
        sayings.append(new_text)
        meanings[new_text] = new_meaning
        vectors = vectorizer.fit_transform(sayings)
        return f"Added new saying: {new_text}", new_text

# Main loop
if __name__ == "__main__":
    print("Saying Completer AI")
    print("Enter some words to complete a proverb or common saying, or 'quit' to exit. (Press 'e' or 'E' to exit)")
    while True:
        user_input = input("Enter words: ").strip()
        if user_input.lower() == 'quit' or user_input.lower() == 'e':
            break
        result, saying = complete_sentence(user_input)
        print(result)
        if saying:
            correct = input("Is this completion correct? (y/n): ").strip().lower()
            if correct == 'n':
                print("Please provide the correct full saying and its meaning.")
                new_text = input("Full saying: ")
                new_meaning = input("Meaning: ")
                # Add to database
                data['sayings'].append({"text": new_text, "meaning": new_meaning})
                with open('database.JSON', 'w') as f:
                    json.dump(data, f, indent=2)
                # Update vectors
                sayings.append(new_text)
                meanings[new_text] = new_meaning
                vectors = vectorizer.fit_transform(sayings)
                print(f"Learned new saying: {new_text}")
            want_meaning = input("Do you want the meaning? (y/n): ").strip().lower()
            if want_meaning == 'y':
                print(f"Meaning: {meanings[saying]}")
