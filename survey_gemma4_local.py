import requests

# Ollama model tag for Gemma 4 (e.g. gemma4:4b, gemma4:2b); use `ollama pull gemma4` if needed
OLLAMA_MODEL = "gemma4:latest"

# Sample survey questions
survey_questions = [
    "How satisfied are you with your current role? (1-5)",
    "How would you rate the work environment? (1-5)",
    "How often do you receive recognition for your work? (1-5)",
    "Please describe your day-to-day tasks.",
    "What challenges are you currently facing in your role?",
    "Would you recommend this organization to others? Why or why not?"
]

def get_ollama_response(prompt):
    url = "http://localhost:11434/api/generate"
    headers = {
        'Content-Type': 'application/json',
    }

    data = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(url, json=data, headers=headers, timeout=120)
        if response.status_code == 200:
            try:
                return response.json().get("response", "No answer provided")
            except ValueError:
                return "No answer provided"
        else:
            print(f"Error from Ollama API: {response.status_code}")
            return "No answer provided"
    except requests.RequestException as e:
        print(f"An error occurred while connecting to the Ollama API: {e}")
        return "No answer provided"

def is_valid_numeric_response(response):
    try:
        num = int(response)
        return 1 <= num <= 5
    except ValueError:
        return False

def main():
    responses = []
    ollama_feedbacks = []

    print("Welcome to the Employee Satisfaction Survey!")

    for question in survey_questions[:3]:  # First three questions are numeric
        while True:
            print(question)
            user_response = input("Your response: ")
            if is_valid_numeric_response(user_response):
                responses.append(user_response)

                # Send the user's response to Gemma 4 via Ollama
                ollama_answer = get_ollama_response(f"Question: {question}\nUser Response: {user_response}")
                print(f"Gemma 4 feedback: {ollama_answer}\n")
                ollama_feedbacks.append(ollama_answer)

                break
            else:
                print("Invalid input. Please enter a number between 1 and 5.")

    for question in survey_questions[3:]:  # Remaining questions are open-ended
        print(question)
        user_response = input("Your response: ")
        responses.append(user_response)

        # Send the user's response to Gemma 4 via Ollama
        ollama_answer = get_ollama_response(f"Question: {question}\nUser Response: {user_response}")
        print(f"Gemma 4 feedback: {ollama_answer}\n")
        ollama_feedbacks.append(ollama_answer)

    # Calculate satisfaction score (for simplicity, averaging the numeric responses)
    average_score = sum(int(r) for r in responses[:3]) / 3

    # Save responses and feedback to a local file
    with open("employee_satisfaction_survey.txt", "w", encoding="utf-8") as f:
        for i, response in enumerate(responses):
            f.write(f"Question {i+1}: {survey_questions[i]}\n")
            f.write(f"User Response: {response}\n")
            f.write(f"Gemma 4 feedback: {ollama_feedbacks[i]}\n\n")

        # Generate manager report
        f.write("\nManager Report:\n")
        for i, response in enumerate(responses[:3]):
            f.write(f"Question {i+1}: {survey_questions[i]}\n")
            f.write(f"User Response: {response}\n")
            f.write(f"Gemma 4 feedback: {ollama_feedbacks[i]}\n\n")

        # Summary of open-ended responses
        f.write("\nSummary of Open-Ended Responses:\n")
        for q_idx, response in enumerate(responses[3:], start=3):
            q_num = q_idx + 1
            f.write(f"Question {q_num}: {survey_questions[q_idx]}\n")
            f.write(f"User Response: {response}\n")
            f.write(f"Gemma 4 feedback: {ollama_feedbacks[q_idx]}\n\n")

    # Print manager report to the terminal
    print("\nManager Report:")
    for i, response in enumerate(responses[:3]):
        print(f"Question {i+1}: {survey_questions[i]}")
        print(f"User Response: {response}")
        print(f"Gemma 4 feedback: {ollama_feedbacks[i]}\n")

    # Print summary of open-ended responses to the terminal
    print("\nSummary of Open-Ended Responses:")
    for q_idx, response in enumerate(responses[3:], start=3):
        q_num = q_idx + 1
        print(f"Question {q_num}: {survey_questions[q_idx]}")
        print(f"User Response: {response}")
        print(f"Gemma 4 feedback: {ollama_feedbacks[q_idx]}\n")

    print(f"\nThank you for participating! Your overall satisfaction score is: {average_score:.2f}/5")

if __name__ == "__main__":
    main()