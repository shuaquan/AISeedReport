# 汇报材料 page-03

## PPT内容部分prompt 

```

主标题内容: "训练营目标"
副标题内容: "三个层面"


Bullet:  包含以下3点
"认知": 其下的解释为: "接受 AI，完成认知转变" 
"应用": 其下的解释为: "熟练工具，真正用于工作" 
"扩散": 其下解释为:"带团队使用，回部门扩散"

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