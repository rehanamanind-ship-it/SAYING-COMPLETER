import sys
import json
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
except Exception:
    print('scikit-learn is required. Install with: pip install scikit-learn')
    sys.exit(1)
import pyttsx3

# Initialize TTS
tts_engine = pyttsx3.init()
tts_engine.setProperty('rate', 180)
voices = tts_engine.getProperty('voices')
for v in voices:
    if 'male' in v.name.lower():
        tts_engine.setProperty('voice', v.id)
        break

def speak(text):
    print(text)
    try:
        tts_engine.say(text)
        tts_engine.runAndWait()
    except Exception:
        pass

# Load database
with open('database.JSON', 'r', encoding='utf-8') as f:
    data = json.load(f)

sayings = [s['text'] for s in data.get('sayings', [])]
meanings = {s['text']: s['meaning'] for s in data.get('sayings', [])}

# Build vectorizer
vectorizer = TfidfVectorizer(ngram_range=(1,2))
vectors = vectorizer.fit_transform(sayings) if len(sayings) > 0 else None

def complete_sentence(user_input):
    global sayings, meanings, vectors, vectorizer, data
    if not user_input or user_input.strip() == '':
        return "Type something.", None
    if vectors is None:
        return "No sayings in the database.", None

    user_vec = vectorizer.transform([user_input])
    similarities = cosine_similarity(user_vec, vectors)[0]
    sorted_indices = similarities.argsort()[::-1]
    top_indices = sorted_indices[:3]
    threshold = 0.3
    matches = [sayings[i] for i in top_indices if similarities[i] > threshold]

    if len(matches) > 1:
        msg = "Yo, I found a few matches. Which one you think it is?"
        print(msg); speak(msg)
        for i, opt in enumerate(matches):
            print(f"{i+1}: {opt}")
            speak(f"Number {i+1}: {opt}")
        try:
            choice = int(input("Pick one, dude: ").strip()) - 1
            if 0 <= choice < len(matches):
                saying = matches[choice]
                if saying.lower().startswith(user_input.lower()):
                    completion = saying[len(user_input):]
                    return f"Completed sentence: {user_input}{completion}", saying
                return f"Selected: {saying}", saying
            else:
                speak("Nah, that's not right. Try again!")
                return "", None
        except Exception:
            speak("Come on, just type a number!")
            return "", None
    elif len(matches) == 1:
        saying = matches[0]
        if saying.lower().startswith(user_input.lower()):
            completion = saying[len(user_input):]
            return f"Completed sentence: {user_input}{completion}", saying
        return f"Best match: {saying}", saying
    else:
        speak("Hmm, I don't know that one. Can you tell me the full saying?")
        new_text = input("The full saying: ").strip()
        new_meaning = input("What's it mean?: ").strip()
        if new_text:
            data['sayings'].append({"text": new_text, "meaning": new_meaning})
            with open('database.JSON', 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            sayings.append(new_text)
            meanings[new_text] = new_meaning
            vectorizer = TfidfVectorizer(ngram_range=(1,2))
            vectors = vectorizer.fit_transform(sayings)
            return f"Added new saying: {new_text}", new_text
        return "No saying added.", None

# Main loop
if __name__ == "__main__":
    greeting = "Yo, what's up! I'm your Saying Completer buddy!"
    print(greeting)
    speak(greeting)
    instruction = "Just type in some words and I'll help you complete a proverb or saying. Type quit or e whenever you wanna bounce."
    print(instruction)
    speak(instruction)
    while True:
        prompt = "What's your saying?: "
        speak(prompt)
        user_input = input(prompt).strip()
        if user_input.lower() == 'quit' or user_input.lower() == 'e':
            bye = "Alright, catch you later!"
            speak(bye)
            break
        result, saying = complete_sentence(user_input)
        print(result)
        speak(result)
        if saying:
            question = "You got it right, dude? "
            speak(question)
            correct = input("Is this completion correct? (y/n): ").strip().lower()
            if correct == 'n':
                msg = "Oops, my bad! What's the real saying?"
                print(msg)
                speak(msg)
                prompt1 = "The actual saying: "
                speak(prompt1)
                new_text = input(prompt1)
                prompt2 = "And what's it mean?: "
                speak(prompt2)
                new_meaning = input(prompt2)
                # Add to database
                data['sayings'].append({"text": new_text, "meaning": new_meaning})
                with open('database.JSON', 'w') as f:
                    json.dump(data, f, indent=2)
                # Update vectors
                sayings.append(new_text)
                meanings[new_text] = new_meaning
                vectors = vectorizer.fit_transform(sayings)
                learned = f"Awesome! I got it: {new_text}"
                print(learned)
                speak(learned)
            question = "You wanna know what it means?: "
            speak(question)
            want_meaning = input("You wanna know what it means? (y/n): ").strip().lower()
            if want_meaning == 'y':
                meaning_text = f"Meaning: {meanings[saying]}"
                print(meaning_text)
                speak(meaning_text)
