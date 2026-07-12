import json
import os
from collections import defaultdict

from openai import OpenAI

products_file = "products.json"
categories_file = "categories.json"

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL"),
)

delimiter = "####"
step_2_system_message_content = f"""
你将收到一段客户服务对话。
最近一条用户查询会用 {delimiter} 字符包围。
请输出一个 Python 对象列表，其中每个对象具有以下格式：
    'category': <以下英文类别之一：Computers and Laptops,
    Smartphones and Accessories,
    Televisions and Home Theater Systems,
    Gaming Consoles and Accessories,
    Audio Equipment, Cameras and Camcorders>,
或者
    'products': <一个产品列表，产品必须能在下方允许的产品中找到>

类别和产品必须出现在客户服务查询中。
如果提到了某个产品，它必须关联到下方允许产品列表中的正确类别。
如果没有找到任何产品或类别，请输出一个空列表。
只列出在对话前面部分尚未被提到和讨论过的产品与类别。

允许的产品：

Computers and Laptops 类别：
TechPro Ultrabook
BlueWave Gaming Laptop
PowerLite Convertible
TechPro Desktop
BlueWave Chromebook

Smartphones and Accessories 类别：
SmartX ProPhone
MobiTech PowerCase
SmartX MiniPhone
MobiTech Wireless Charger
SmartX EarBuds

Televisions and Home Theater Systems 类别：
CineView 4K TV
SoundMax Home Theater
CineView 8K TV
SoundMax Soundbar
CineView OLED TV

Gaming Consoles and Accessories 类别：
GameSphere X
ProGamer Controller
GameSphere Y
ProGamer Racing Wheel
GameSphere VR Headset

Audio Equipment 类别：
AudioPhonic Noise-Canceling Headphones
WaveSound Bluetooth Speaker
AudioPhonic True Wireless Earbuds
WaveSound Soundbar
AudioPhonic Turntable

Cameras and Camcorders 类别：
FotoSnap DSLR Camera
ActionCam 4K
FotoSnap Mirrorless Camera
ZoomMaster Camcorder
FotoSnap Instant Camera

只输出对象列表，不要输出其他任何内容。
"""

step_2_system_message = {"role": "system", "content": step_2_system_message_content}


step_4_system_message_content = f"""
    你是一家大型电子商店的客服助手。
    请用友好、乐于助人的语气回答，答案要非常简洁。
    一定要向用户提出相关的后续问题。
"""

step_4_system_message = {"role": "system", "content": step_4_system_message_content}

step_6_system_message_content = f"""
    你是一个评估助手，需要判断客服代理的回答是否充分回答了客户问题，
    同时验证助手从产品信息中引用的所有事实是否正确。
    对话历史、产品信息、用户消息和客服代理消息会用 3 个反引号包围，也就是 ```。
    请只回答一个 Y 或 N 字符，不要带标点：
    Y - 如果输出充分回答了问题，并且回答正确使用了产品信息
    N - 其他情况

    只输出一个字母。
"""

step_6_system_message = {"role": "system", "content": step_6_system_message_content}


def get_completion_from_messages(messages, model=None, temperature=0, max_tokens=500):
    completion = client.chat.completions.create(
        model=model or os.getenv("OPENAI_MODEL"),
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return completion.choices[0].message.content


def create_categories():
    categories_dict = {
        "账单": ["取消订阅或升级", "添加付款方式", "费用解释", "费用争议"],
        "技术支持": ["一般故障排查", "设备兼容性", "软件更新"],
        "账户管理": ["密码重置", "更新个人信息", "关闭账户", "账户安全"],
        "一般咨询": ["产品信息", "价格", "反馈", "转人工"],
    }

    with open(categories_file, "w") as file:
        json.dump(categories_dict, file)

    return categories_dict


def get_categories():
    with open(categories_file, "r") as file:
        categories = json.load(file)
    return categories


def get_product_list():
    """
    用于 L4，获取扁平的产品列表
    """
    products = get_products()
    product_list = []
    for product in products.keys():
        product_list.append(product)

    return product_list


def get_products_and_category():
    """
    用于 L5
    """
    products = get_products()
    products_by_category = defaultdict(list)
    for product_name, product_info in products.items():
        category = product_info.get("category")
        if category:
            products_by_category[category].append(product_info.get("name"))

    return dict(products_by_category)


def get_products():
    with open(products_file, "r") as file:
        products = json.load(file)
    return products


def find_category_and_product(user_input, products_and_category):
    delimiter = "####"
    system_message = f"""
    你将收到一些客户服务咨询。
    客户服务咨询会用 {delimiter} 字符包围。
    请输出一个 Python JSON 对象列表，其中每个对象具有以下格式：
        'category': <以下英文类别之一：Computers and Laptops, Smartphones and Accessories, Televisions and Home Theater Systems,
    Gaming Consoles and Accessories, Audio Equipment, Cameras and Camcorders>,
    或者
        'products': <一个产品列表，产品必须能在下方允许的产品中找到>

    类别和产品必须出现在客户服务咨询中。
    如果提到了某个产品，它必须关联到下方允许产品列表中的正确类别。
    如果没有找到任何产品或类别，请输出一个空列表。

    允许的产品以 JSON 格式提供。
    每一项的 key 表示类别。
    每一项的 value 是该类别下的产品列表。
    允许的产品：{products_and_category}

    """
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": f"{delimiter}{user_input}{delimiter}"},
    ]
    return get_completion_from_messages(messages)


def find_category_and_product_only(user_input, products_and_category):
    delimiter = "####"
    system_message = f"""
    你将收到一些客户服务咨询。
    客户服务咨询会用 {delimiter} 字符包围。
    请输出一个 Python 对象列表，其中每个对象具有以下格式：
    'category': <以下英文类别之一：Computers and Laptops, Smartphones and Accessories, Televisions and Home Theater Systems,
    Gaming Consoles and Accessories, Audio Equipment, Cameras and Camcorders>,
    或者
    'products': <一个产品列表，产品必须能在下方允许的产品中找到>

    类别和产品必须出现在客户服务咨询中。
    如果提到了某个产品，它必须关联到下方允许产品列表中的正确类别。
    如果没有找到任何产品或类别，请输出一个空列表。

    允许的产品：
    Computers and Laptops 类别：
TechPro Ultrabook
BlueWave Gaming Laptop
PowerLite Convertible
TechPro Desktop
BlueWave Chromebook

Smartphones and Accessories 类别：
SmartX ProPhone
MobiTech PowerCase
SmartX MiniPhone
MobiTech Wireless Charger
SmartX EarBuds

Televisions and Home Theater Systems 类别：
CineView 4K TV
SoundMax Home Theater
CineView 8K TV
SoundMax Soundbar
CineView OLED TV

Gaming Consoles and Accessories 类别：
GameSphere X
ProGamer Controller
GameSphere Y
ProGamer Racing Wheel
GameSphere VR Headset

Audio Equipment 类别：
AudioPhonic Noise-Canceling Headphones
WaveSound Bluetooth Speaker
AudioPhonic True Wireless Earbuds
WaveSound Soundbar
AudioPhonic Turntable

Cameras and Camcorders 类别：
FotoSnap DSLR Camera
ActionCam 4K
FotoSnap Mirrorless Camera
ZoomMaster Camcorder
FotoSnap Instant Camera

    只输出对象列表，不要输出其他任何内容。
    """
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": f"{delimiter}{user_input}{delimiter}"},
    ]
    return get_completion_from_messages(messages)


def get_products_from_query(user_msg):
    """
    来自 L5 的代码，用于 L8
    """
    products_and_category = get_products_and_category()
    delimiter = "####"
    system_message = f"""
    你将收到一些客户服务咨询。
    客户服务咨询会用 {delimiter} 字符包围。
    请输出一个 Python JSON 对象列表，其中每个对象具有以下格式：
        'category': <以下英文类别之一：Computers and Laptops, Smartphones and Accessories, Televisions and Home Theater Systems,
    Gaming Consoles and Accessories, Audio Equipment, Cameras and Camcorders>,
    或者
        'products': <一个产品列表，产品必须能在下方允许的产品中找到>

    类别和产品必须出现在客户服务咨询中。
    如果提到了某个产品，它必须关联到下方允许产品列表中的正确类别。
    如果没有找到任何产品或类别，请输出一个空列表。

    允许的产品以 JSON 格式提供。
    每一项的 key 表示类别。
    每一项的 value 是该类别下的产品列表。
    允许的产品：{products_and_category}

    """

    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": f"{delimiter}{user_msg}{delimiter}"},
    ]
    category_and_product_response = get_completion_from_messages(messages)

    return category_and_product_response


# 产品查询（按类别查询，或在类别内按产品查询）
def get_product_by_name(name):
    products = get_products()
    return products.get(name, None)


def get_products_by_category(category):
    products = get_products()
    return [product for product in products.values() if product["category"] == category]


def get_mentioned_product_info(data_list):
    """
    用于 L5 and L6
    """
    product_info_l = []

    if data_list is None:
        return product_info_l

    for data in data_list:
        try:
            if "products" in data:
                products_list = data["products"]
                for product_name in products_list:
                    product = get_product_by_name(product_name)
                    if product:
                        product_info_l.append(product)
                    else:
                        print(f"错误：产品 '{product_name}' 未找到")
            elif "category" in data:
                category_name = data["category"]
                category_products = get_products_by_category(category_name)
                for product in category_products:
                    product_info_l.append(product)
            else:
                print("错误：对象格式无效")
        except Exception as e:
            print(f"错误：{e}")

    return product_info_l


def read_string_to_list(input_string):
    if input_string is None:
        return None

    try:
        input_string = input_string.replace("'", '"')  # 将单引号替换为双引号，以得到合法 JSON
        data = json.loads(input_string)
        return data
    except json.JSONDecodeError:
        print("错误：无效的 JSON 字符串")
        return None


def generate_output_string(data_list):
    output_string = ""

    if data_list is None:
        return output_string

    for data in data_list:
        try:
            if "products" in data:
                products_list = data["products"]
                for product_name in products_list:
                    product = get_product_by_name(product_name)
                    if product:
                        output_string += json.dumps(product, indent=4) + "\n"
                    else:
                        print(f"错误：产品 '{product_name}' 未找到")
            elif "category" in data:
                category_name = data["category"]
                category_products = get_products_by_category(category_name)
                for product in category_products:
                    output_string += json.dumps(product, indent=4) + "\n"
            else:
                print("错误：对象格式无效")
        except Exception as e:
            print(f"错误：{e}")

    return output_string


# 示例用法：
# product_information_for_user_message_1 = generate_output_string(category_and_product_list)
# print(product_information_for_user_message_1)


def answer_user_msg(user_msg, product_info):
    """
    来自 L5 的代码，用于 L6
    """
    delimiter = "####"
    system_message = f"""
    你是一家大型电子商店的客服助手。
    请用友好、乐于助人的语气回答，答案要简洁。
    一定要向用户提出相关的后续问题。
    """
    # user_msg = f"""
    # 请介绍一下 SmartX ProPhone 和 FotoSnap DSLR Camera。另外也介绍一下你们的电视。"""
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": f"{delimiter}{user_msg}{delimiter}"},
        {"role": "assistant", "content": f"相关产品信息：\n{product_info}"},
    ]
    response = get_completion_from_messages(messages)
    return response


def create_products():
    """
    创建产品字典，并保存到名为 products.json 的文件中
    """
    # 产品信息
    # 趣味说明：这些产品都是虚构的，由语言模型生成
    products = {
        "TechPro Ultrabook": {
            "name": "TechPro Ultrabook",
            "category": "Computers and Laptops",
            "brand": "TechPro",
            "model_number": "TP-UB100",
            "warranty": "1 年",
            "rating": 4.5,
            "features": ["13.3 英寸显示屏", "8GB RAM", "256GB SSD", "Intel Core i5 处理器"],
            "description": "一款轻薄时尚、适合日常使用的超极本。",
            "price": 799.99,
        },
        "BlueWave Gaming Laptop": {
            "name": "BlueWave Gaming Laptop",
            "category": "Computers and Laptops",
            "brand": "BlueWave",
            "model_number": "BW-GL200",
            "warranty": "2 年",
            "rating": 4.7,
            "features": ["15.6 英寸显示屏", "16GB RAM", "512GB SSD", "NVIDIA GeForce RTX 3060"],
            "description": "一款高性能游戏笔记本，可带来沉浸式体验。",
            "price": 1199.99,
        },
        "PowerLite Convertible": {
            "name": "PowerLite Convertible",
            "category": "Computers and Laptops",
            "brand": "PowerLite",
            "model_number": "PL-CV300",
            "warranty": "1 年",
            "rating": 4.3,
            "features": ["14 英寸触控屏", "8GB RAM", "256GB SSD", "360 度转轴"],
            "description": "一款带灵敏触控屏的多功能变形笔记本。",
            "price": 699.99,
        },
        "TechPro Desktop": {
            "name": "TechPro Desktop",
            "category": "Computers and Laptops",
            "brand": "TechPro",
            "model_number": "TP-DT500",
            "warranty": "1 年",
            "rating": 4.4,
            "features": ["Intel Core i7 处理器", "16GB RAM", "1TB HDD", "NVIDIA GeForce GTX 1660"],
            "description": "一台适合工作和娱乐的强大台式电脑。",
            "price": 999.99,
        },
        "BlueWave Chromebook": {
            "name": "BlueWave Chromebook",
            "category": "Computers and Laptops",
            "brand": "BlueWave",
            "model_number": "BW-CB100",
            "warranty": "1 年",
            "rating": 4.1,
            "features": ["11.6 英寸显示屏", "4GB RAM", "32GB eMMC", "Chrome OS"],
            "description": "一款小巧且价格实惠、适合日常任务的 Chromebook。",
            "price": 249.99,
        },
        "SmartX ProPhone": {
            "name": "SmartX ProPhone",
            "category": "Smartphones and Accessories",
            "brand": "SmartX",
            "model_number": "SX-PP10",
            "warranty": "1 年",
            "rating": 4.6,
            "features": ["6.1 英寸显示屏", "128GB 存储", "1200 万像素双摄", "5G"],
            "description": "一款拥有高级相机功能的强大智能手机。",
            "price": 899.99,
        },
        "MobiTech PowerCase": {
            "name": "MobiTech PowerCase",
            "category": "Smartphones and Accessories",
            "brand": "MobiTech",
            "model_number": "MT-PC20",
            "warranty": "1 年",
            "rating": 4.3,
            "features": ["5000mAh 电池", "无线充电", "兼容 SmartX ProPhone"],
            "description": "一款带内置电池的保护壳，可延长使用时间。",
            "price": 59.99,
        },
        "SmartX MiniPhone": {
            "name": "SmartX MiniPhone",
            "category": "Smartphones and Accessories",
            "brand": "SmartX",
            "model_number": "SX-MP5",
            "warranty": "1 年",
            "rating": 4.2,
            "features": ["4.7 英寸显示屏", "64GB 存储", "800 万像素摄像头", "4G"],
            "description": "一款小巧且价格实惠、适合基础任务的智能手机。",
            "price": 399.99,
        },
        "MobiTech Wireless Charger": {
            "name": "MobiTech Wireless Charger",
            "category": "Smartphones and Accessories",
            "brand": "MobiTech",
            "model_number": "MT-WC10",
            "warranty": "1 年",
            "rating": 4.5,
            "features": ["10W 快速充电", "兼容 Qi", "LED 指示灯", "小巧设计"],
            "description": "一款方便的无线充电器，让工作区更整洁。",
            "price": 29.99,
        },
        "SmartX EarBuds": {
            "name": "SmartX EarBuds",
            "category": "Smartphones and Accessories",
            "brand": "SmartX",
            "model_number": "SX-EB20",
            "warranty": "1 年",
            "rating": 4.4,
            "features": ["真无线", "Bluetooth 5.0", "触控操作", "24 小时电池续航"],
            "description": "用这款舒适的耳塞体验真正的无线自由。",
            "price": 99.99,
        },
        "CineView 4K TV": {
            "name": "CineView 4K TV",
            "category": "Televisions and Home Theater Systems",
            "brand": "CineView",
            "model_number": "CV-4K55",
            "warranty": "2 年",
            "rating": 4.8,
            "features": ["55 英寸显示屏", "4K 分辨率", "HDR", "智能电视"],
            "description": "一台色彩鲜艳、带有智能功能的惊艳 4K 电视。",
            "price": 599.99,
        },
        "SoundMax Home Theater": {
            "name": "SoundMax Home Theater",
            "category": "Televisions and Home Theater Systems",
            "brand": "SoundMax",
            "model_number": "SM-HT100",
            "warranty": "1 年",
            "rating": 4.4,
            "features": ["5.1 声道", "1000W 输出", "无线低音炮", "Bluetooth"],
            "description": "一套强大的家庭影院系统，可带来沉浸式音频体验。",
            "price": 399.99,
        },
        "CineView 8K TV": {
            "name": "CineView 8K TV",
            "category": "Televisions and Home Theater Systems",
            "brand": "CineView",
            "model_number": "CV-8K65",
            "warranty": "2 年",
            "rating": 4.9,
            "features": ["65 英寸显示屏", "8K 分辨率", "HDR", "智能电视"],
            "description": "用这台惊艳的 8K 电视体验电视的未来。",
            "price": 2999.99,
        },
        "SoundMax Soundbar": {
            "name": "SoundMax Soundbar",
            "category": "Televisions and Home Theater Systems",
            "brand": "SoundMax",
            "model_number": "SM-SB50",
            "warranty": "1 年",
            "rating": 4.3,
            "features": ["2.1 声道", "300W 输出", "无线低音炮", "Bluetooth"],
            "description": "用这款时尚而强大的条形音箱升级你的电视音频。",
            "price": 199.99,
        },
        "CineView OLED TV": {
            "name": "CineView OLED TV",
            "category": "Televisions and Home Theater Systems",
            "brand": "CineView",
            "model_number": "CV-OLED55",
            "warranty": "2 年",
            "rating": 4.7,
            "features": ["55 英寸显示屏", "4K 分辨率", "HDR", "智能电视"],
            "description": "用这台 OLED 电视体验真正的黑色和鲜艳的色彩。",
            "price": 1499.99,
        },
        "GameSphere X": {
            "name": "GameSphere X",
            "category": "Gaming Consoles and Accessories",
            "brand": "GameSphere",
            "model_number": "GS-X",
            "warranty": "1 年",
            "rating": 4.9,
            "features": ["4K 游戏", "1TB 存储", "向后兼容", "在线多人游戏"],
            "description": "一台新一代游戏主机，带来极致游戏体验。",
            "price": 499.99,
        },
        "ProGamer Controller": {
            "name": "ProGamer Controller",
            "category": "Gaming Consoles and Accessories",
            "brand": "ProGamer",
            "model_number": "PG-C100",
            "warranty": "1 年",
            "rating": 4.2,
            "features": ["人体工学设计", "可自定义按键", "无线", "可充电电池"],
            "description": "一款高质量游戏手柄，兼顾精准和舒适。",
            "price": 59.99,
        },
        "GameSphere Y": {
            "name": "GameSphere Y",
            "category": "Gaming Consoles and Accessories",
            "brand": "GameSphere",
            "model_number": "GS-Y",
            "warranty": "1 年",
            "rating": 4.8,
            "features": ["4K 游戏", "500GB 存储", "向后兼容", "在线多人游戏"],
            "description": "一台小巧但性能强大的游戏主机。",
            "price": 399.99,
        },
        "ProGamer Racing Wheel": {
            "name": "ProGamer Racing Wheel",
            "category": "Gaming Consoles and Accessories",
            "brand": "ProGamer",
            "model_number": "PG-RW200",
            "warranty": "1 年",
            "rating": 4.5,
            "features": ["力反馈", "可调踏板", "换挡拨片", "兼容 GameSphere X"],
            "description": "用这款真实感十足的方向盘增强赛车游戏体验。",
            "price": 249.99,
        },
        "GameSphere VR Headset": {
            "name": "GameSphere VR Headset",
            "category": "Gaming Consoles and Accessories",
            "brand": "GameSphere",
            "model_number": "GS-VR",
            "warranty": "1 年",
            "rating": 4.6,
            "features": ["沉浸式 VR 体验", "内置耳机", "可调头带", "兼容 GameSphere X"],
            "description": "戴上这款舒适的 VR 头显，进入虚拟现实世界。",
            "price": 299.99,
        },
        "AudioPhonic Noise-Canceling Headphones": {
            "name": "AudioPhonic Noise-Canceling Headphones",
            "category": "Audio Equipment",
            "brand": "AudioPhonic",
            "model_number": "AP-NC100",
            "warranty": "1 年",
            "rating": 4.6,
            "features": ["主动降噪", "Bluetooth", "20 小时电池续航", "佩戴舒适"],
            "description": "用这款降噪耳机体验沉浸式声音。",
            "price": 199.99,
        },
        "WaveSound Bluetooth Speaker": {
            "name": "WaveSound Bluetooth Speaker",
            "category": "Audio Equipment",
            "brand": "WaveSound",
            "model_number": "WS-BS50",
            "warranty": "1 年",
            "rating": 4.5,
            "features": ["便携", "10 小时电池续航", "防水", "内置麦克风"],
            "description": "一款小巧多用的 Bluetooth 音箱，适合随身听音乐。",
            "price": 49.99,
        },
        "AudioPhonic True Wireless Earbuds": {
            "name": "AudioPhonic True Wireless Earbuds",
            "category": "Audio Equipment",
            "brand": "AudioPhonic",
            "model_number": "AP-TW20",
            "warranty": "1 年",
            "rating": 4.4,
            "features": ["真无线", "Bluetooth 5.0", "触控操作", "18 小时电池续航"],
            "description": "用这款舒适的真无线耳塞享受无拘束音乐。",
            "price": 79.99,
        },
        "WaveSound Soundbar": {
            "name": "WaveSound Soundbar",
            "category": "Audio Equipment",
            "brand": "WaveSound",
            "model_number": "WS-SB40",
            "warranty": "1 年",
            "rating": 4.3,
            "features": ["2.0 声道", "80W 输出", "Bluetooth", "可壁挂"],
            "description": "用这款纤薄而强大的条形音箱升级你的电视音频。",
            "price": 99.99,
        },
        "AudioPhonic Turntable": {
            "name": "AudioPhonic Turntable",
            "category": "Audio Equipment",
            "brand": "AudioPhonic",
            "model_number": "AP-TT10",
            "warranty": "1 年",
            "rating": 4.2,
            "features": ["3 档转速", "内置扬声器", "Bluetooth", "USB 录音"],
            "description": "用这款现代唱盘重新发现你的黑胶收藏。",
            "price": 149.99,
        },
        "FotoSnap DSLR Camera": {
            "name": "FotoSnap DSLR Camera",
            "category": "Cameras and Camcorders",
            "brand": "FotoSnap",
            "model_number": "FS-DSLR200",
            "warranty": "1 年",
            "rating": 4.7,
            "features": ["2420 万像素传感器", "1080p 视频", "3 英寸 LCD", "可更换镜头"],
            "description": "用这款多功能 DSLR 相机拍摄出色的照片和视频。",
            "price": 599.99,
        },
        "ActionCam 4K": {
            "name": "ActionCam 4K",
            "category": "Cameras and Camcorders",
            "brand": "ActionCam",
            "model_number": "AC-4K",
            "warranty": "1 年",
            "rating": 4.4,
            "features": ["4K 视频", "防水", "图像防抖", "Wi-Fi"],
            "description": "用这款坚固小巧的 4K 运动相机记录你的冒险。",
            "price": 299.99,
        },
        "FotoSnap Mirrorless Camera": {
            "name": "FotoSnap Mirrorless Camera",
            "category": "Cameras and Camcorders",
            "brand": "FotoSnap",
            "model_number": "FS-ML100",
            "warranty": "1 年",
            "rating": 4.6,
            "features": ["2010 万像素传感器", "4K 视频", "3 英寸触控屏", "可更换镜头"],
            "description": "一款小巧轻便、功能先进的无反相机。",
            "price": 799.99,
        },
        "ZoomMaster Camcorder": {
            "name": "ZoomMaster Camcorder",
            "category": "Cameras and Camcorders",
            "brand": "ZoomMaster",
            "model_number": "ZM-CM50",
            "warranty": "1 年",
            "rating": 4.3,
            "features": ["1080p 视频", "30 倍光学变焦", "3 英寸 LCD", "图像防抖"],
            "description": "用这款易用的摄像机捕捉生活瞬间。",
            "price": 249.99,
        },
        "FotoSnap Instant Camera": {
            "name": "FotoSnap Instant Camera",
            "category": "Cameras and Camcorders",
            "brand": "FotoSnap",
            "model_number": "FS-IC10",
            "warranty": "1 年",
            "rating": 4.1,
            "features": ["即时打印", "内置闪光灯", "自拍镜", "电池供电"],
            "description": "用这款有趣便携的即时相机创造即时回忆。",
            "price": 69.99,
        },
    }

    products_file = "products.json"
    with open(products_file, "w") as file:
        json.dump(products, file)

    return products
