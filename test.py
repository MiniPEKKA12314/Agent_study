from openai import OpenAI
import os
from dotenv import load_dotenv, find_dotenv
_ = load_dotenv(find_dotenv()) 

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
)


def get_completion(messages,model="gpt-5.5"):
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0,
    )
    assistant_output = response.choices[0].message.content
    messages.append({"role":"assistant","content":assistant_output})
    return assistant_output

def main():
    messages=[{"role":"system","content":"你是一个多功能人工智能助手,用来回答用户问题"}]
    while True:
        prompt = input("输入提示词:")
        if prompt.strip() == "退出":
            break
        messages.append({"role":"user","content":prompt})
        print("AI输出:",end="")
        print(get_completion(messages))

if __name__ == "__main__":
    main()