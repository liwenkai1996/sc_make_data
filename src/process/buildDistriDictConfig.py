
# 默认十等分
# 输入的数字为2000表示 0-2000十等分的统计和2000以外的统计,这里宽高统一用相同的尺寸,后一个数字3000是边界,超过3000就是异常值
# 数量少于100的不区间统计,直接统计所有结果,用total表示
# none表示该数据中没有此类别

backgroud_config = {
    "gap": "none",
    "ground": "200,300",
    "head": "total",
    "helmet": "60, 100",
    "offground": "200, 300",
    "safebelt": "total",
    "vest": "total",
    "puddle": "1500,2000",
    "crane": "2000, 2500",
    "tower crane": "total",
    "hook": "200,300",
    "machine": "total",
    "ship": "total",
    "slogan": "total"
}

dianli_config = {
    "gap": "total",
    "ground": "2000,3000",
    "head": "300,500",
    "helmet": "500,700",
    "offground": "3000,4000",
    "safebelt": "2000,3000",
    "vest": "total",
    "puddle": "none",
    "crane": "600,800",
    "tower crane": "none",
    "hook": "total",
    "machine": "total",
    "ship": "none",
    "slogan": "500,1000"
}

gongdi_config = {
    "gap": "600,1000",
    "ground": "200,300",
    "head":  "60,100",
    "helmet": "60,100",
    "offground": "200,500",
    "safebelt":  "100,200",
    "vest":  "100,200",
    "puddle": "700,2000",
    "crane": "1000,2500",
    "tower crane": "2200,2500",
    "hook":  "200,400",
    "machine": "500,1000",
    "ship":  "300,800",
    "slogan": "100,200"
}


other_config = {
    "gap": "total",
    "ground": "600,800",
    "head":  "100,200",
    "helmet": "200, 400",
    "offground": "400,600",
    "safebelt":  "total",
    "vest":  "200,400",
    "puddle": "total",
    "crane": "500,1000",
    "tower crane": "400, 800",
    "hook":  "total",
    "machine": "300, 1000",
    "ship":  "none",
    "slogan": "total"
}

soda_config = {
    "gap": "200, 600",
    "ground": "300,1000",
    "head":  "50,100",
    "helmet": "100,300",
    "offground": "100,400",
    "safebelt":  "100,200",
    "vest":  "100,500",
    "puddle": "800,1000",
    "crane": "500,1000",
    "tower crane": "1500,2000",
    "hook":  "300,600",
    "machine": "600,1000",
    "ship":  "total",
    "slogan": "200,600"
}

visDrone_config = {
    "gap": "100,200",
    "ground": "100, 200",
    "head":  "60, 100",
    "helmet": "60, 100",
    "offground": "total",
    "safebelt":  "total",
    "vest":  "60,100",
    "puddle": "total",
    "crane": "200,300",
    "tower crane": "total",
    "hook":  "total",
    "machine": "200,300",
    "ship": "100,200",
    "slogan": "total"
}
distriDictConfig = {
    "background": backgroud_config,
    "dianli": dianli_config,
    "gongdi": gongdi_config,
    "other": other_config,
    "soda": soda_config,
    "visDrone": visDrone_config,

}
