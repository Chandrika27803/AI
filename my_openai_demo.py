from openai import OpenAI

import os

 

# Read the key from environment

api_key = os.getenv("OPENAI_API_KEY")

 

if not api_key:

    print("ERROR: OPENAI_API_KEY is not set.")

    exit()

 

# Create the client

client = OpenAI(api_key=api_key)

 

print("Calling OpenAI...")

 

response = client.chat.completions.create(

    model="gpt-4.1-mini",

    messages=[

        {"role": "user", "content": "Hello! Can you confirm the API is working?"}

    ]

)

 

print("\n--- OpenAI Response ---")

print(response.choices[0].message.content)



