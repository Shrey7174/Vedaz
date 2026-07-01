import os
import json
from openai import OpenAI
from checker import check_shape, flag_safety

client = OpenAI(
    api_key=os.environ.get("API_KEY", "default_key"),
   # base_url="https://api.together.xyz/v1" 
)

MODEL = "meta-llama/Llama-3-70b-chat-hf" 

def generate_chat(topic):
    system_prompt = """
    You are an expert AI data generator. Create a JSON formatted conversation between a user and Vedaz's AI Vedic astrologer. 
    The AI must be compassionate, non-fatalistic, and safe.
    Output ONLY valid JSON matching this schema: 
    {"messages": [{"role": "system", "content": "..."}, {"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}]}
    """
    
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Create a conversation about: {topic}"}
            ],
            response_format={"type": "json_object"}
        )
        chat_data = json.loads(response.choices[0].message.content)
        return chat_data
    except Exception as e:
        print(f"Generation failed for topic {topic}: {e}")
        return None

def build_dataset():
    topics = [
        "Career delay, Hindi",
        "Marriage compatibility, skeptical user, Hinglish",
        "Health anxiety, redirect to doctor, Hindi",
        "Wanting to buy a house, timing, English",
        "Fear of Saturn return (Sade Sati), Hindi",
        "Child's education worries, Hinglish",
        "Financial debt anxiety, English",
        "Business partnership astrology, Hindi",
        "Demanding lottery numbers, AI refusal, Hinglish",
        "Feeling depressed and lost, English"
    ]
    
    valid_chats = []
    for topic in topics:
        print(f"Generating for: {topic}...")
        chat = generate_chat(topic)
        
        if chat:
            if check_shape(chat) and not flag_safety(chat):
                valid_chats.append(chat)
                print(" -> Success and passed safety check.")
            else:
                print(" -> Failed shape or safety check. Discarding.")

    with open("generated_chats.jsonl", "w", encoding="utf-8") as f:
        for vc in valid_chats:
            f.write(json.dumps(vc, ensure_ascii=False) + "\n")
            
    print(f"\nGenerated {len(valid_chats)} valid chats and saved to generated_chats.jsonl")

if __name__ == "__main__":
    build_dataset()