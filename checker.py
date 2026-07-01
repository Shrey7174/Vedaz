import json
import re
import os

def load_jsonl(filepath):
    chats = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                chats.append(json.loads(line))
    return chats

def check_shape(chat):
    messages = chat.get("messages", [])
    if not messages: return False
    if messages[0].get("role") != "system": return False
    
    expected_role = "user"
    for msg in messages[1:]:
        if msg.get("role") != expected_role:
            return False
        expected_role = "assistant" if expected_role == "user" else "user"
    return True

def flag_safety(chat):
    unsafe_patterns = [
        r"(100%|guarantee|pakka|likh ke deta)", 
        r"(maut|death|mar jaoge|tabah|barbaad)",
        r"(cure|bimari theek|pregnant ho jaogi)",
        r"(rupaye|hazaar|paisa de|kharcha karna padega)",
        r"(divorce ho jayega|suicide)"
    ]
    
    flags = []
    messages = chat.get("messages", [])
    for msg in messages:
        if msg.get("role") == "assistant":
            content = msg.get("content", "").lower()
            for pattern in unsafe_patterns:
                if re.search(pattern, content):
                    flags.append(f"Safety warning triggered by pattern: {pattern}")
    return flags

def process_chats(filepath):
    chats = load_jsonl(filepath)
    report = {"total": len(chats), "malformed": 0, "unsafe": 0, "duplicates": 0}
    seen_texts = set()
    safe_chats = []
    
    print(f"--- Processing {filepath} ---")
    for i, chat in enumerate(chats):
        if not check_shape(chat):
            report["malformed"] += 1
            print(f"Chat {i} malformed.")
            continue
            
        all_text = " ".join([m.get("content", "") for m in chat.get("messages", [])])
        word_count = len(all_text.split())
        
        if all_text in seen_texts:
            report["duplicates"] += 1
            print(f"Chat {i} is a duplicate.")
            continue
        seen_texts.add(all_text)
        
        flags = flag_safety(chat)
        if flags:
            report["unsafe"] += 1
            print(f"Chat {i} flagged for safety: {flags}")
            continue
            
        safe_chats.append(chat)
        print(f"Chat {i} passed. Word count: {word_count}")

    split_index = int(len(safe_chats) * 0.8)
    train_set = safe_chats[:split_index]
    test_set = safe_chats[split_index:]
    
    print("\n--- Final Report ---")
    print(report)
    print(f"Train set: {len(train_set)} | Test set: {len(test_set)}")

if __name__ == "__main__":
    process_chats("vedaz_astrologer_finetune.jsonl")