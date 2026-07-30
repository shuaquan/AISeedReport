# AISeedReport - 中恒博瑞 AI Native 种子训练营汇报材料生成器

本项目用于自动生成「中恒博瑞 AI Native 种子训练营」的 PPT 风格汇报材料图片，通过 AI 图像生成技术创建高质量、科技感的演示页面。

## 项目概述

这是一个基于 OpenRouter GPT-Image-2 模型的自动化 PPT 图片生成系统，可以根据结构化的内容定义（Markdown 格式）批量生成统一风格的演示页面图片。

**主要特点：**
- 🎨 统一的视觉风格：科技感、专业品牌设计
- 📐 标准规格：1920x1080 (16:9) 高清输出
- 🤖 AI 驱动：使用 OpenRouter GPT-Image-2 模型生成
- 📄 内容驱动：通过 Markdown 文件定义页面内容
- 🎯 自动化：批量生成，风格一致

## 项目结构

```
AISeedReport/
├── README.md                          # 项目说明文档
├── resources/                         # 资源文件目录
│   ├── assets/                        # 素材资源
│   │   └── style/                     # 样式规范
│   │       └── image_style.md         # 图片统一成图规范
│   ├── content/                       # 内容定义文件
│   │   ├── page01.md                  # 封面页（标题+姓名）
│   │   ├── page02.md                  # 为什么办训练营
│   │   ├── page03.md                  # 第3页内容
│   │   ├── page04.md                  # 第4页内容
│   │   ├── page05.md                  # 第5页内容
│   │   ├── page06.md                  # 第6页内容
│   │   ├── page07.md                  # 第7页内容
│   │   ├── page08.md                  # 第8页内容
│   │   └── page09.md                  # 要求与结营（结束页）
│   └── prepare/                       # 预处理文件
├── tools/                             # 工具脚本
│   ├── or_gpt_image_2_tool.py        # OpenRouter 图像生成工具
│   └── or_gpt_image_2_edit_tool.py   # OpenRouter 图像编辑/融合工具
└── output/                            # 输出目录
    ├── image/                         # 背景图等素材
    │   └── background.png             # 统一背景图
    ├── page/                          # 生成的页面图片
    │   ├── page01.png                 # 封面页
    │   ├── page02.png                 # 第2页
    │   └── ...                        # 其他页面
    └── AISEEDREPORT.html              # HTML 展示页面

```

## 快速开始

### 环境要求

- Python 3.7+
- OpenRouter API Key

### 安装依赖

```bash
pip install requests
```

### 配置环境变量

设置 OpenRouter API Key：

```bash
export OPENROUTER_AUTH_TOKEN="your-api-key-here"
```

### 生成单个页面

使用 Python 调用工具生成页面：

```python
from tools.or_gpt_image_2_edit_tool import edit_image_or

# 定义内容 prompt
prompt = """
主标题: "中恒博瑞 AI Native种子训练营"
副标题: "李海波"

排版要求：居中显示，主标题大字纯白色，副标题小字白色到浅蓝渐变
风格要求：科技感、专业品牌设计
"""

# 生成图片
result = edit_image_or(
    prompt=prompt,
    input_images="output/image/background.png",
    quality="high",
    aspect_ratio="16:9",
    resolution="1K",
    save_to="output/page/page01.png"
)

print(f"生成成功: {result['path']}")
```

## 内容定义规范

每个页面的内容定义文件（`resources/content/pageXX.md`）包含以下部分：

### 1. PPT 内容部分 prompt

定义页面的文字内容、布局要求：

```markdown
## PPT内容部分prompt

主标题: "标题内容"
副标题: "副标题内容"

Bullet: 包含以下3点
"要点1": 其下的解释为: "说明1"
"要点2": 其下的解释为: "说明2"
"要点3": 其下的解释为: "说明3"
```

### 2. 其余成图 prompt 规格

引用统一的样式规范：

```markdown
## 其余成图prompt规格
参见 @resources/assets/style/image_style.md
```

### 3. 输出配置

```markdown
## output
导出到 output/page 目录
```

## 样式规范

所有生成的图片遵循统一的视觉规范（定义在 `resources/assets/style/image_style.md`）：

### 图片规格
- **尺寸**：1920x1080
- **宽高比**：16:9
- **质量**：high
- **底图**：output/image/background.png

### 排版要求
- **主标题**：上方靠左，距顶部约 1/20，左侧从宽度 1/6 开始，粗体现代无衬线
- **主标题宽度**：约占画面宽度 50%
- **副标题**：主标题下方，字号约为主标题的 1/3
- **Bullet**：主标题下方列表，字号为主标题的 1/3
- **留白**：整体留白合理，无大片空闲区域

### 字体颜色
- **主标题**：纯白色（solid white），无渐变、无描边、无发光
- **副标题**：白色渐变为浅蓝
- **Bullet**：浅蓝渐变为白色
- **概括说明**：重点突出的白色
- **数字**：橙色加粗（用于对比，但编号除外）

### 质量要求
- 所有文字逐字准确，区分大小写
- 不要多余文字、乱码、随机字母、水印
- 背景不干扰文字
- 专业品牌设计水准

## 工具说明

### or_gpt_image_2_tool.py

纯文本生成图片工具，根据 prompt 从零生成图片。

**主要函数：** `generate_image_or(prompt, quality, aspect_ratio, resolution, save_to)`

### or_gpt_image_2_edit_tool.py

图像编辑/融合工具，在已有图片基础上进行编辑。

**主要函数：** `edit_image_or(prompt, input_images, quality, aspect_ratio, resolution, save_to)`

**参数说明：**
- `prompt`: 图像生成/编辑指令（自然语言）
- `input_images`: 输入图片路径或 URL（可以是单个或列表）
- `quality`: 图片质量 - "low" / "medium" / "high"
- `aspect_ratio`: 宽高比 - "1:1" / "4:3" / "3:2" / "16:9" / "9:16"
- `resolution`: 分辨率 - "1K" / "2K" / "4K"
- `save_to`: 保存路径（可选）

## 页面内容概览

本汇报材料共包含 9 页：

1. **Page 01** - 封面页：「中恒博瑞 AI Native种子训练营」+ 姓名
2. **Page 02** - 为什么办训练营：应用、扩散、实战
3. **Page 03-08** - 具体内容页
4. **Page 09** - 要求与结营：达标、复用、转变

## 注意事项

1. **环境变量**：使用前务必设置 `OPENROUTER_AUTH_TOKEN`
2. **临时文件**：生成完成后建议删除临时脚本，避免下次误用
3. **文字准确性**：生成时确保所有文字逐字准确，特别注意中文显示
4. **备份文件**：`output/page/` 中的 `*_bk*.png` 为历史备份，可按需清理
5. **成本控制**：OpenRouter API 按使用计费，建议测试时使用较低分辨率

## 开发建议

### 批量生成脚本示例

```python
import sys
from pathlib import Path
from tools.or_gpt_image_2_edit_tool import edit_image_or

# 定义所有页面配置
pages = [
    {
        "num": "01",
        "prompt": "封面页内容...",
    },
    {
        "num": "02",
        "prompt": "第二页内容...",
    },
    # ... 更多页面
]

# 批量生成
for page in pages:
    print(f"正在生成 page{page['num']}...")
    result = edit_image_or(
        prompt=page['prompt'],
        input_images="output/image/background.png",
        quality="high",
        aspect_ratio="16:9",
        resolution="1K",
        save_to=f"output/page/page{page['num']}.png"
    )
    print(f"✓ 完成: {result['path']}")
```

## 问题排查

### 常见错误

1. **RuntimeError: 环境变量 OPENROUTER_AUTH_TOKEN 未设置**
   - 解决：`export OPENROUTER_AUTH_TOKEN="your-key"`

2. **FileNotFoundError: 输入图片不存在**
   - 解决：检查 `output/image/background.png` 是否存在

3. **文字显示不正确**
   - 解决：检查 prompt 中的文字是否准确，尝试重新生成

4. **生成速度慢**
   - 解决：正常现象，high quality + 1K resolution 需要较长时间（~30-60秒）

## 许可证

内部项目，仅供中恒博瑞使用。

## 联系方式

如有问题，请联系项目负责人。
