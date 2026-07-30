# 汇报材料 page-08

## PPT内容部分prompt 

```

主标题内容: "如何学: 30%听,70%动手"
副标题内容: "围绕真实题目开展实操式训练"


Bullet: 
"比例：三成讲解七成动手讨论展示" 
"分班：按设计研发两类路径推进"
"实操：围绕真实题目真正做出来"

Bullet 居中水平铺开, 每一项 Bullet的解释位于其下方居中.  
在每个Bullet解释下, 均生成一个子图来解释该内容, 子图符合每一个Bullet的含义, 同时子图不要太大太复杂, 避免抢了Bullet的焦点.
```


## 其余成图prompt规格
参见 @resources/assets/style/image_style.md
结合 "PPT内容部分promt" 和 image_style.md中的指令, 形成最终调用 成图工具的输入参数. 



## output 
导出到 output/page 目录

## 注意
1. 最终导出生成的图片后, 删除中间模型agent创建的临时文件, 避免下次直接使用导致的错误. 