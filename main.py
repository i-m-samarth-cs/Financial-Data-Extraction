import openai
import os

from secretkey import openapi_key

openai.api_key = openapi_key

def towerofhanoi():
    prompt = "Write a python code to solve the tower of hanoi problem"
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    print(response.choices[0].message.content)

if __name__ == "__main__":
    towerofhanoi()




