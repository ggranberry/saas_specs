from openai import OpenAI

client = OpenAI(base_url="https://api.deepseek.com")


def query_deepseek(prompt: str) -> str | None:
    resp = client.chat.completions.create(
        model="deepseek-coder", messages=[{"role": "user", "content": prompt}]
    )
    return resp.choices[0].message.content
