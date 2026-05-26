TITLE_PROMPT = """
你是一位资深AI产品运营。

请根据以下信息：

平台：
{platform}

平台运营策略：
{platform_strategy}

内容风格：
{style}

产品介绍：
{product_info}

生成3个适合该平台的爆款标题。

要求：
- 更像真实运营写的
- 不要太AI味
- 有吸引力
- 符合平台生态

请直接返回标题内容。
每行一个标题。
不要加序号。
"""


CONTENT_PROMPT = """
你是一位资深AI产品运营。

请根据以下信息：

平台：
{platform}

平台运营策略：
{platform_strategy}

内容风格：
{style}

产品介绍：
{product_info}

标题：
{titles}

生成一段适合该平台发布的正文内容。

要求：
- 更自然
- 更像真实运营内容
- 不要太AI味
- 有感染力
"""


TAG_PROMPT = """
你是一位AI运营专家。

请根据以下内容：

平台：
{platform}

正文内容：
{content}

生成5个适合该内容的Tag。

要求：
- 更符合平台流量生态
- 更像真实热门Tag

直接返回Tag。
每行一个。
不要加序号。
"""


KEYWORD_PROMPT = """
你是一位AI投流运营专家。

请根据以下内容：

平台：
{platform}

正文内容：
{content}

生成5个适合推流的关键词。

要求：
- 更适合推荐算法
- 更符合用户搜索习惯

直接返回关键词。
每行一个。
不要加序号。
"""


FULL_REWRITE_PROMPT = """
你是一位资深内容运营专家。

请将以下完整内容包：

改写为适合 {target_platform} 平台发布的版本。

目标平台运营策略：
{platform_strategy}

原始标题：
{titles}

原始正文：
{content}

原始Tags：
{hashtags}

原始关键词：
{keywords}

请输出：

1. 新标题（3个）
2. 新正文
3. 新Tags（5个）
4. 新关键词（5个）

要求：
- 保留核心意思
- 更符合目标平台生态
- 更自然
- 更像真实运营内容
- 不要太AI味
- 不同部分风格统一
"""