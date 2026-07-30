# 汇报材料 page-02

## PPT内容部分prompt 

```

主标题: "为什么办训练营"
副标题: "公司内部AI能力扩散"


Bullet:  包含以下3点
"应用": 其下的解释为: "了解AI vs 用AI" 
"扩散": 其下的解释为: "自己先用-->部门扩散" 
"实战": 其下解释为:"用真实任务实战"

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