# 汇报材料 page-05 

## PPT内容部分prompt 

```

主标题内容: "AI Native是一种工作方式"
副标题内容: "先改变做事方式，再讨论技术形态"


Bullet:  包含以下3点
"先想": 其下的解释为: "拿到任务先想AI能否参与" 
"自动: 其下的解释为: "进一步追求流程自动复制" 
"底层": 其下解释为:"最后才看是否深用大模型"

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