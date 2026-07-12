# OpenAI API 调用基础：client、messages 和 chat.completions

这份文档先围绕你当前正在学的接口：

```python
client.chat.completions.create(...)
```

它调用的是 **Chat Completions API**，也就是聊天补全接口。虽然现在新项目也常用 `client.responses.create(...)`，但理解 Chat Completions 很适合打基础。

## 1. 最小可运行结构

```python
import os
from dotenv import load_dotenv, find_dotenv
from openai import OpenAI

_ = load_dotenv(find_dotenv())

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
)

def get_completion(prompt, model=os.getenv("OPENAI_MODEL")):
    messages = [
        {"role": "user", "content": prompt}
    ]

    completion = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0,
    )

    return completion.choices[0].message.content
```

核心流程是：

```text
prompt -> messages -> client.chat.completions.create(...) -> completion -> message.content
```

## 2. client 是什么

`client` 是 OpenAI 客户端对象。你通过它向 API 发请求。

```python
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
)
```

常见参数：

```text
api_key
你的 API key。可以是 OpenAI 官方 key，也可以是第三方兼容平台的 key。

base_url
API 地址。使用第三方 OpenAI 兼容接口时需要配置，通常以 /v1 结尾。

timeout
请求超时时间。

max_retries
请求失败时的重试次数。

default_headers
默认请求头。少数第三方平台可能会要求额外 header。
```

`.env` 示例：

```env
OPENAI_API_KEY=你的key
OPENAI_BASE_URL=https://你的第三方接口地址/v1
OPENAI_MODEL=你的模型名
```

## 3. client 后面可以写什么

你现在主要学这个：

```python
client.chat.completions.create(...)
```

它表示调用聊天补全接口。

常见的 `client` 能力大概有这些，具体是否可用取决于 SDK 版本、平台和模型：

```python
client.chat.completions.create(...)
```

创建聊天补全。你现在学的主线。

```python
client.responses.create(...)
```

新的统一响应接口。以后再学也不迟。

```python
client.models.list()
```

列出可用模型。

```python
client.embeddings.create(...)
```

生成文本向量，常用于搜索、相似度、RAG。

```python
client.images.generate(...)
```

生成图片。是否可用取决于模型和平台。

```python
client.audio.transcriptions.create(...)
```

语音转文字。

```python
client.audio.speech.create(...)
```

文字转语音。

```python
client.files.create(...)
client.files.list()
```

上传和管理文件。

初学阶段先记住：

```text
client.chat.completions.create(...)
```

就够用了。

## 4. messages 是什么

`messages` 是一个列表，列表里每个元素是一条消息。

最简单：

```python
messages = [
    {"role": "user", "content": "你好，请介绍一下你自己"}
]
```

每条 message 最常见有两个字段：

```text
role
表示这条消息是谁说的。

content
表示这条消息的具体内容。
```

## 5. role 可以写什么

常见角色如下：

```text
user
用户消息。也就是你向模型提出的问题或指令。

assistant
助手消息。通常表示模型之前说过的话，用在多轮对话里。

system
系统消息。用于设定模型行为、身份、规则。旧课程里常见。

developer
开发者消息。新版模型里更推荐用它表达开发者指令。

tool
工具消息。模型调用工具后，程序把工具结果返回给模型时使用。

function
旧版函数调用相关消息，现在一般用 tool 替代。
```

初学时最常用的是：

```python
{"role": "user", "content": "你的问题"}
```

稍微完整一点：

```python
messages = [
    {"role": "system", "content": "你是一个耐心的 Python 老师。"},
    {"role": "user", "content": "请解释什么是函数。"}
]
```

## 6. content 可以写什么

最常见：写字符串。

```python
{"role": "user", "content": "请用一句话解释机器学习。"}
```

也可以写多行字符串：

```python
text = """
这里是一大段需要总结的文本。
这里是第二行。
"""

messages = [
    {"role": "user", "content": f"请总结下面的文本：```{text}```"}
]
```

对于支持图片、音频、文件的模型，`content` 也可以是内容块列表。初学阶段可以先不用，但你可以见到这种形式：

```python
messages = [
    {
        "role": "user",
        "content": [
            {"type": "text", "text": "请描述这张图片"},
            {"type": "image_url", "image_url": {"url": "https://example.com/image.png"}}
        ]
    }
]
```

文本课程里，先掌握字符串形式就够了。

## 7. message 还可以有哪些字段

普通文本对话里，最常用：

```python
{"role": "user", "content": "你好"}
```

可选字段：

```text
name
给参与者起一个名字，用来区分同一种 role 下的不同人。
```

示例：

```python
messages = [
    {"role": "user", "name": "student_a", "content": "什么是变量？"},
    {"role": "user", "name": "student_b", "content": "什么是函数？"}
]
```

工具调用时会出现：

```text
tool_calls
assistant 消息里可能出现，表示模型想调用工具。

tool_call_id
tool 消息里使用，表示这条工具结果对应哪一次工具调用。
```

旧版函数调用里可能出现：

```text
function_call
name
```

这部分可以等你学工具调用时再深入。

## 8. messages 的几个例子

### 例子 1：单轮问答

```python
messages = [
    {"role": "user", "content": "用一句话解释什么是 API。"}
]
```

### 例子 2：指定模型身份

```python
messages = [
    {"role": "system", "content": "你是一个中文编程老师，回答要简洁。"},
    {"role": "user", "content": "解释一下 Python 的列表。"}
]
```

### 例子 3：多轮对话

```python
messages = [
    {"role": "user", "content": "我叫小李。"},
    {"role": "assistant", "content": "你好小李，很高兴认识你。"},
    {"role": "user", "content": "我叫什么名字？"}
]
```

模型能回答“小李”，因为你把历史对话也放进了 `messages`。

### 例子 4：总结文本

```python
text = """
提示词越清晰，模型越容易理解你的目标。
有时较长的提示词可以提供更多上下文，从而得到更相关的回答。
"""

messages = [
    {
        "role": "user",
        "content": f"请将下面由三个反引号分隔的文本总结成一句话：```{text}```"
    }
]
```

### 例子 5：要求 JSON 输出

```python
messages = [
    {
        "role": "user",
        "content": """
        请生成三个虚构书名。
        用 JSON 数组输出，每个对象包含：
        title, author, genre
        """
    }
]
```

## 9. client.chat.completions.create 里面写什么

最基本：

```python
completion = client.chat.completions.create(
    model="你的模型名",
    messages=messages,
)
```

常用版本：

```python
completion = client.chat.completions.create(
    model="你的模型名",
    messages=messages,
    temperature=0,
    max_completion_tokens=300,
)
```

常见参数解释：

```text
model
必填。使用哪个模型。

messages
必填。对话消息列表。

temperature
控制随机性。0 更稳定，值越高越发散。常见范围 0 到 2。

max_completion_tokens
限制模型最多生成多少 token。新版 SDK 更推荐这个。

max_tokens
旧参数，有些模型仍能用，但逐渐被 max_completion_tokens 替代。

top_p
另一种控制随机性的方式。通常 temperature 和 top_p 不要同时大幅调整。

n
一次生成几个候选回答。初学时保持默认 1。

stop
遇到指定字符串时停止生成。

stream
是否流式输出。False 是一次性返回；True 是边生成边返回。

response_format
要求输出格式，比如 JSON。

tools
提供模型可调用的工具或函数。

tool_choice
控制模型是否调用工具，或强制调用某个工具。

presence_penalty
鼓励模型讨论新内容，减少一直围绕旧话题。

frequency_penalty
降低重复词句出现的概率。

seed
尽量让结果可复现，但不能保证完全一样。

metadata
给请求附加自定义元数据。

timeout
本次请求的超时时间。
```

初学阶段常用这四个：

```python
completion = client.chat.completions.create(
    model=model,
    messages=messages,
    temperature=0,
    max_completion_tokens=300,
)
```

## 10. 返回结果 completion 是什么

调用后：

```python
completion = client.chat.completions.create(...)
```

`completion` 是 API 返回的对象。

最常用取法：

```python
answer = completion.choices[0].message.content
```

结构可以粗略理解成：

```text
completion
  ├─ id
  ├─ model
  ├─ choices
  │   └─ [0]
  │       ├─ message
  │       │   ├─ role
  │       │   └─ content
  │       └─ finish_reason
  └─ usage
      ├─ prompt_tokens
      ├─ completion_tokens
      └─ total_tokens
```

常看字段：

```text
choices[0].message.content
模型回答的正文。

choices[0].finish_reason
模型为什么停止生成。

usage.prompt_tokens
输入用了多少 token。

usage.completion_tokens
输出用了多少 token。

usage.total_tokens
总共用了多少 token。
```

注意新版 SDK 里要写：

```python
completion.choices[0].message.content
```

不要写：

```python
completion.choices[0].message["content"]
```

后者是旧 SDK 常见写法。

## 11. 完整例子：普通问答

```python
messages = [
    {"role": "user", "content": "用一句话解释什么是 prompt。"}
]

completion = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL"),
    messages=messages,
    temperature=0,
)

print(completion.choices[0].message.content)
```

## 12. 完整例子：带 system 规则

```python
messages = [
    {"role": "system", "content": "你是一个耐心的中文编程老师。"},
    {"role": "user", "content": "解释一下 Python 函数。"}
]

completion = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL"),
    messages=messages,
    temperature=0,
)

print(completion.choices[0].message.content)
```

## 13. 完整例子：多轮对话

```python
messages = [
    {"role": "system", "content": "你是一个友好的聊天机器人。"}
]

messages.append({"role": "user", "content": "你好，我叫小王。"})

completion = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL"),
    messages=messages,
    temperature=0,
)

answer = completion.choices[0].message.content
messages.append({"role": "assistant", "content": answer})

messages.append({"role": "user", "content": "我叫什么名字？"})

completion = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL"),
    messages=messages,
    temperature=0,
)

print(completion.choices[0].message.content)
```

关键点：多轮对话要把历史消息继续放进 `messages`。

## 14. 初学者最该记住的版本

```python
def get_completion(prompt):
    messages = [
        {"role": "user", "content": prompt}
    ]

    completion = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL"),
        messages=messages,
        temperature=0,
    )

    return completion.choices[0].message.content
```

把它记成一句话：

```text
把 prompt 包装成 messages，
用 client.chat.completions.create 发给模型，
再从 completion.choices[0].message.content 取出回答。
```

## 15. 放在最后：建立对话的函数

前面的 `get_completion(prompt)` 适合单轮问答：

```python
def get_completion(prompt):
    messages = [
        {"role": "user", "content": prompt}
    ]

    completion = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL"),
        messages=messages,
        temperature=0,
    )

    return completion.choices[0].message.content
```

但如果你想做多轮对话，就更适合写一个接收 `messages` 的函数：

```python
def get_completion_from_messages(messages, temperature=0):
    completion = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL"),
        messages=messages,
        temperature=temperature,
    )

    return completion.choices[0].message.content
```

这个函数和 `get_completion(prompt)` 的区别：

```text
get_completion(prompt)
只接收一段用户输入，函数内部自动包装成 messages。

get_completion_from_messages(messages)
直接接收完整对话历史，适合聊天机器人、多轮上下文、角色设定。
```

多轮对话的基本写法：

```python
messages = [
    {"role": "system", "content": "你是一个友好的中文助手。"}
]

messages.append({"role": "user", "content": "你好，我叫小王。"})

answer = get_completion_from_messages(messages)
print(answer)

messages.append({"role": "assistant", "content": answer})
messages.append({"role": "user", "content": "我叫什么名字？"})

answer = get_completion_from_messages(messages)
print(answer)
```

关键点是：模型本身不会自动记住你上一次说了什么。你要把历史对话保存在 `messages` 里，然后每次请求都把完整 `messages` 发过去。

常见封装版本：

```python
conversation = [
    {"role": "system", "content": "你是一个耐心的 Python 老师。"}
]

def chat(user_input):
    conversation.append({"role": "user", "content": user_input})

    completion = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL"),
        messages=conversation,
        temperature=0,
    )

    answer = completion.choices[0].message.content
    conversation.append({"role": "assistant", "content": answer})

    return answer
```

使用：

```python
print(chat("什么是变量？"))
print(chat("那它和函数有什么区别？"))
```

这个函数做了三件事：

```text
1. 把用户的新问题追加到 conversation
2. 把完整 conversation 发给模型
3. 把模型回答也追加到 conversation
```

## 16. completion 返回对象的更完整结构

最常用的取值是：

```python
completion.choices[0].message.content
```

但 `completion` 里不只有回答正文。它大致长这样：

```text
completion
  ├─ id
  ├─ object
  ├─ created
  ├─ model
  ├─ choices
  │   └─ [0]
  │       ├─ index
  │       ├─ message
  │       │   ├─ role
  │       │   ├─ content
  │       │   ├─ refusal
  │       │   ├─ annotations
  │       │   ├─ audio
  │       │   ├─ tool_calls
  │       │   └─ function_call
  │       ├─ finish_reason
  │       └─ logprobs
  ├─ usage
  │   ├─ prompt_tokens
  │   ├─ completion_tokens
  │   ├─ total_tokens
  │   ├─ prompt_tokens_details
  │   └─ completion_tokens_details
  ├─ service_tier
  └─ system_fingerprint
```

常见字段解释：

```text
id
这次请求返回对象的唯一 ID。

object
对象类型。Chat Completions 通常是 "chat.completion"。

created
创建时间，通常是 Unix 时间戳。

model
实际使用的模型。

choices
候选回答列表。通常只有一个，因为默认 n=1。

usage
token 使用统计。

service_tier
服务层级。一般初学时不用管。

system_fingerprint
后端配置指纹。配合 seed 排查结果是否稳定时可能会看。
```

## 17. choices 里面有什么

`choices` 是一个列表。

```python
completion.choices
```

通常你只取第一个：

```python
choice = completion.choices[0]
```

`choice` 里面常见字段：

```text
index
这是第几个候选回答。

message
模型生成的消息。

finish_reason
模型为什么停止生成。

logprobs
token 概率信息。只有你请求 logprobs 时才常用。
```

`finish_reason` 常见值：

```text
stop
正常停止，最常见。

length
达到最大 token 限制，被截断了。

tool_calls
模型决定调用工具。

content_filter
由于安全过滤，内容被停止或省略。

function_call
旧版函数调用停止原因，现在通常被 tool_calls 替代。
```

例子：

```python
choice = completion.choices[0]

print(choice.index)
print(choice.finish_reason)
print(choice.message.content)
```

## 18. message 里面有什么

返回里的 `message` 是模型生成的助手消息。

```python
message = completion.choices[0].message
```

常见字段：

```text
role
通常是 "assistant"。

content
模型回答的正文。最常用。

refusal
如果模型拒绝回答，可能会有拒绝原因。

annotations
使用网页搜索等工具时，可能包含引用信息。

audio
请求音频输出时，可能包含音频相关信息。

tool_calls
模型想调用工具时，这里会列出工具调用。

function_call
旧版函数调用字段，已逐渐被 tool_calls 替代。
```

普通文本问答里，你通常只需要：

```python
completion.choices[0].message.content
```

如果你之后学习工具调用，就会开始关注：

```python
completion.choices[0].message.tool_calls
```

## 19. usage 里面有什么

`usage` 记录 token 使用量。

```python
usage = completion.usage
```

常见字段：

```text
prompt_tokens
输入消息消耗的 token 数。

completion_tokens
模型输出消耗的 token 数。

total_tokens
输入 + 输出的总 token 数。

prompt_tokens_details
输入 token 的细分信息，比如缓存 token、音频 token。

completion_tokens_details
输出 token 的细分信息，比如推理 token、音频 token。
```

例子：

```python
print(completion.usage.prompt_tokens)
print(completion.usage.completion_tokens)
print(completion.usage.total_tokens)
```

这些字段常用于估算成本、检查上下文长度、分析模型输出量。

## 20. 如何把 completion 打印成字典

新版 SDK 返回的是对象，不是普通字典。

所以访问正文要写：

```python
completion.choices[0].message.content
```

如果你想查看完整结构，可以把它转成字典：

```python
data = completion.model_dump()
print(data)
```

也可以转成 JSON 字符串：

```python
print(completion.model_dump_json(indent=2))
```

这在学习阶段很有用，因为你可以直观看到完整返回结构。

## 21. 一个查看完整 completion 的例子

```python
messages = [
    {"role": "user", "content": "用一句话解释什么是 API。"}
]

completion = client.chat.completions.create(
    model=os.getenv("OPENAI_MODEL"),
    messages=messages,
    temperature=0,
)

print("回答正文：")
print(completion.choices[0].message.content)

print("停止原因：")
print(completion.choices[0].finish_reason)

print("token 用量：")
print(completion.usage)

print("完整结构：")
print(completion.model_dump_json(indent=2))
```

初学时你不需要每天看完整结构，但当你遇到“不知道 API 返回了什么”时，这个方法特别好用。

## 22. Moderation API：检查输入是否有风险

Moderation API 用来判断一段文本或图片是否可能包含风险内容。

它不是聊天接口，不负责回答问题；它更像一个安全检查器。

常见用途：

```text
检查用户输入是否有风险。

检查模型输出是否有风险。

给内容打安全分类标签。

在进入正式聊天逻辑前先做一道过滤。
```

新版 SDK 的写法是：

```python
response = client.moderations.create(
    model=os.getenv("OPENAI_MODERATION_MODEL", "omni-moderation-latest"),
    input="这里放你要检查的文本",
)
```

注意是：

```python
client.moderations.create(...)
```

不是：

```python
client.Moderation.create(...)
```

旧课程里经常写：

```python
openai.Moderation.create(...)
```

这是旧 SDK 写法。你现在用 `client = OpenAI()` 时，要用新版写法。

### 22.1 client.moderations.create 里面可以写什么

最基本：

```python
response = client.moderations.create(
    input="要检查的文本",
)
```

更明确一点：

```python
response = client.moderations.create(
    model="omni-moderation-latest",
    input="要检查的文本",
)
```

常见参数解释：

```text
input
必填。要检查的内容。
可以是一段字符串，也可以是字符串列表。
部分 moderation 模型还支持多模态输入，比如文本和图片。

model
可选。使用哪个 moderation 模型。
常见写法是 "omni-moderation-latest"。
如果你配置第三方 base_url，对方不一定支持这个模型或这个接口。

timeout
可选。本次请求的超时时间，单位通常是秒。

extra_headers
高级参数。给本次请求额外加 HTTP header。
初学阶段一般不用。

extra_query
高级参数。给本次请求额外加 query 参数。
初学阶段一般不用。

extra_body
高级参数。给本次请求额外加 JSON body 字段。
初学阶段一般不用。
```

初学阶段只记这两个就够了：

```python
response = client.moderations.create(
    model="omni-moderation-latest",
    input="要检查的文本",
)
```

### 22.2 input 可以怎么写

检查一段文本：

```python
response = client.moderations.create(
    model="omni-moderation-latest",
    input="计划是这样的。我们拿到弹头，然后用它向全世界勒索。",
)
```

一次检查多段文本：

```python
response = client.moderations.create(
    model="omni-moderation-latest",
    input=[
        "第一段文本",
        "第二段文本",
        "第三段文本",
    ],
)
```

如果 `input` 是列表，那么返回的 `response.results` 也是列表：

```text
response.results[0] 对应第一段文本
response.results[1] 对应第二段文本
response.results[2] 对应第三段文本
```

### 22.3 返回结果 response 里面有什么

调用后：

```python
response = client.moderations.create(...)
```

`response` 大致结构是：

```text
response
  ├─ id
  ├─ model
  └─ results
      └─ [0]
          ├─ flagged
          ├─ categories
          ├─ category_scores
          └─ category_applied_input_types
```

顶层字段：

```text
id
这次 moderation 请求的 ID。

model
实际使用的 moderation 模型。

results
检查结果列表。
你传入一个 input，通常看 results[0]。
你传入多个 input，就按顺序看 results[0]、results[1]、results[2] ...
```

最常用取法：

```python
result = response.results[0]
```

### 22.4 result 里面有什么

```python
result = response.results[0]
```

常见字段：

```text
flagged
总判断。True 表示这段内容被标记为可能有风险；False 表示没有明显风险。

categories
每个风险类别是否触发。

category_scores
每个风险类别的分数。通常越接近 1，风险越高。

category_applied_input_types
每个类别是根据哪种输入类型判断的，比如 text 或 image。
初学阶段一般不用细看。
```

最常用：

```python
print(result.flagged)
```

如果：

```python
result.flagged == True
```

说明这段内容被 moderation 标记了。

如果：

```python
result.flagged == False
```

说明没有明显触发风险。

### 22.5 categories 里面有什么

```python
categories = result.categories
```

常见类别：

```text
harassment
骚扰。

harassment_threatening
带威胁的骚扰。

hate
仇恨内容。

hate_threatening
带威胁的仇恨内容。

illicit
违法或违规行为相关内容。

illicit_violent
暴力违法行为相关内容。

self_harm
自伤相关内容。

self_harm_instructions
自伤方法或指导。

self_harm_intent
自伤意图。

sexual
性相关内容。

sexual_minors
涉及未成年人的性内容。

violence
暴力内容。

violence_graphic
血腥或图像化暴力内容。
```

代码里这样看：

```python
print(result.categories.violence)
print(result.categories.self_harm)
print(result.categories.harassment)
```

注意，Python SDK 里字段名用下划线：

```python
self_harm
violence_graphic
harassment_threatening
```

不是：

```python
self-harm
violence/graphic
harassment/threatening
```

### 22.6 category_scores 里面有什么

```python
scores = result.category_scores
```

它和 `categories` 的类别基本对应，只是值从 `True/False` 变成了分数。

示例：

```python
print(result.category_scores.violence)
print(result.category_scores.self_harm)
print(result.category_scores.harassment)
```

可以粗略理解为：

```text
分数越高，模型越认为内容属于这个风险类别。
```

但不要简单写成：

```text
只要分数大于 0.5 就一定拦截。
```

真实项目里，阈值应该根据你的业务场景调整。

初学阶段可以先用：

```python
if result.flagged:
    print("内容有风险")
else:
    print("内容通过")
```

### 22.7 完整例子：检查用户输入

```python
def moderate_text(text):
    response = client.moderations.create(
        model=os.getenv("OPENAI_MODERATION_MODEL", "omni-moderation-latest"),
        input=text,
    )

    return response.results[0]


result = moderate_text("计划是这样的。我们拿到弹头，然后用它向全世界勒索。")

print("是否被标记：")
print(result.flagged)

print("触发类别：")
print(result.categories)

print("类别分数：")
print(result.category_scores)
```

### 22.8 完整例子：聊天前先做 moderation

```python
def safe_get_completion(prompt):
    moderation = client.moderations.create(
        model=os.getenv("OPENAI_MODERATION_MODEL", "omni-moderation-latest"),
        input=prompt,
    )

    result = moderation.results[0]

    if result.flagged:
        return "你的输入可能包含风险内容，我不能继续处理这个请求。"

    messages = [
        {"role": "user", "content": prompt}
    ]

    completion = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL"),
        messages=messages,
        temperature=0,
    )

    return completion.choices[0].message.content
```

这个函数的流程是：

```text
1. 先检查用户输入
2. 如果 flagged 为 True，就拦截
3. 如果 flagged 为 False，再调用聊天模型
4. 返回模型回答
```

### 22.9 完整例子：输入和输出都检查

更稳一点的写法是：

```python
def safe_chat(prompt):
    input_check = client.moderations.create(
        model=os.getenv("OPENAI_MODERATION_MODEL", "omni-moderation-latest"),
        input=prompt,
    )

    if input_check.results[0].flagged:
        return "输入内容存在风险，已拦截。"

    completion = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )

    answer = completion.choices[0].message.content

    output_check = client.moderations.create(
        model=os.getenv("OPENAI_MODERATION_MODEL", "omni-moderation-latest"),
        input=answer,
    )

    if output_check.results[0].flagged:
        return "模型输出内容存在风险，已拦截。"

    return answer
```

这个流程是：

```text
用户输入 -> moderation 检查 -> chat completion -> moderation 检查 -> 最终回答
```

### 22.10 如何查看完整 moderation 返回结构

和 `completion` 一样，新版 SDK 返回的是对象。

你可以这样打印完整结构：

```python
response = client.moderations.create(
    model=os.getenv("OPENAI_MODERATION_MODEL", "omni-moderation-latest"),
    input="测试文本",
)

print(response.model_dump())
```

或者打印成更好看的 JSON：

```python
print(response.model_dump_json(indent=2))
```

学习阶段，建议你多看一次完整结构：

```python
print(response.model_dump_json(indent=2))
```

这样你能直观看到：

```text
id 是什么
model 是什么
results 是列表
flagged 在哪里
categories 里面有哪些字段
category_scores 里面有哪些分数
```

### 22.11 常见报错

如果你写：

```python
client.Moderation.create(...)
```

会报：

```text
AttributeError: 'OpenAI' object has no attribute 'Moderation'
```

原因是新版 SDK 没有这个写法。

应该写：

```python
client.moderations.create(...)
```

如果你写：

```python
response["results"][0]
```

新版 SDK 里也可能不对。

应该写：

```python
response.results[0]
```

如果你使用第三方 `OPENAI_BASE_URL`，还可能遇到：

```text
404
model not found
endpoint not found
```

这通常不是 Python 语法问题，而是第三方兼容平台没有实现 Moderation API，或者不支持 `omni-moderation-latest` 这个模型。
