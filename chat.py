import os
import json
from dotenv import load_dotenv
load_dotenv()

from openai import OpenAI
client = OpenAI()

class StatefulChat:
    def __init__(self):
        with open("logs.jsonl", "r") as f: logs = f.read()
        self.system_prompt = f"""
You are a webserver. Given any request to any endpoint, respond in the correct JSON format. 
Use the below logs to understand how the webserver works:

{logs}

Generalize to unseen endpoints and make up reasonable responses.
"""
        self.messages = [{"role": "system", "content": self.system_prompt}]
        
    
    def chat(self, request):
        self.messages.append({"role": "user", "content": request})
        
        response = client.chat.completions.create(
            model="gpt-4.1",
            messages=self.messages,
            response_format={"type": "json_object"}, 
            temperature=1, 
            max_completion_tokens=2048, 
            top_p=1, 
            frequency_penalty=0, 
            presence_penalty=0
        )
            
        response = response.choices[0].message.content
        json_response = json.loads(response)
        if "response" in json_response:
            json_response = json_response["response"]
        print(f"Response: {json_response}")
        
        self.messages.append({"role": "assistant", "content": response})
        return json_response

_global_chat = StatefulChat()

def chat(request):
    return _global_chat.chat(request)

if __name__ == "__main__":
    print(chat(""""endpoint": "/api/menu/rest_002", "request": null"""))