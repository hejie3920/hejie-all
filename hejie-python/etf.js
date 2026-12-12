const axios = require("axios");
const { filter, forEach } = require("lodash");

// ETF 行业板块分类及关键词
const sectors = {
    technology: {
        name: "科技",
        keywords: ["科技", "创新", "半导体", "芯片", "5G", "人工智能"],
    },
    finance: {
        name: "金融",
        keywords: ["金融", "银行", "证券", "保险"],
    },
    consumer: {
        name: "消费",
        keywords: ["消费", "食品", "饮料", "白酒"],
    },
    medical: {
        name: "医药",
        keywords: ["医药", "医疗", "生物", "健康"],
    },
    energy: {
        name: "能源",
        keywords: ["能源", "新能源", "光伏", "风电"],
    },
    realestate: {
        name: "房地产",
        keywords: ["房地产", "地产"],
    },
};

// 排除非T+1交易的ETF类型
const excludeTypes = ["QDII", "货币", "黄金", "商品", "原油", "债券", "国债", "信用债", "可转债", "REITs"];

async function fetchETFData() {
    try {
        // 使用天天基金网 API 获取基金数据
        const response = await axios.get("http://fund.eastmoney.com/js/fundcode_search.js", {
            headers: {
                "User-Agent":
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            },
        });

        // 解析响应
        const data = response.data;
        const match = data.match(/var r = (\[.*\]);/);

        if (!match || !match[1]) {
            throw new Error("无法解析响应数据");
        }

        const fundList = JSON.parse(match[1]);
        console.log("总基金数量：", fundList.length);

        // 过滤出T+1交易的ETF基金
        const etfList = fundList.filter((item) => {
            const name = item[2];
            const type = item[3];

            // 1. 必须是ETF或指数型基金
            const isETF =
                (name.includes("ETF") || name.includes("交易型开放式指数")) &&
                (type.includes("ETF") || type.includes("指数型"));

            // 2. 排除非T+1交易的ETF类型
            const isExcluded = excludeTypes.some(
                (excludeType) => name.includes(excludeType) || type.includes(excludeType)
            );

            // 3. 必须是A股ETF（排除跨境、港股等）
            const isA股 =
                !name.includes("港股") &&
                !name.includes("恒生") &&
                !name.includes("纳斯达克") &&
                !name.includes("标普") &&
                !name.includes("道琼斯");

            return isETF && !isExcluded && isA股;
        });

        console.log("T+1交易ETF数量：", etfList.length);
        console.log(
            "前10个T+1交易ETF示例：",
            etfList.slice(0, 10).map((item) => ({
                code: item[0],
                name: item[2],
                type: item[3],
            }))
        );

        // 解析数据
        const result = {};

        forEach(sectors, (sectorInfo, sectorKey) => {
            // 过滤出该板块的ETF
            const sectorETFs = filter(etfList, (item) => {
                const name = item[2];
                // 检查是否包含任一关键词
                return sectorInfo.keywords.some((keyword) => name.includes(keyword));
            });

            console.log(`${sectorInfo.name}板块找到的T+1交易ETF数量：`, sectorETFs.length);
            if (sectorETFs.length > 0) {
                console.log(
                    "匹配到的T+1交易ETF：",
                    sectorETFs.map((item) => item[2])
                );
            }

            if (sectorETFs.length > 0) {
                // 取第一个作为代表
                const etf = sectorETFs[0];
                result[sectorInfo.name] = {
                    code: etf[0],
                    name: etf[2],
                    type: etf[3],
                };
            }
        });

        // 打印结果
        console.log("\n各板块代表性T+1交易ETF：");
        console.log("------------------------");
        forEach(result, (etf, sector) => {
            console.log(`${sector}板块：${etf.code} ${etf.name} (${etf.type})`);
        });
    } catch (error) {
        console.error("获取数据失败：", error.message);
        console.error("错误详情：", error);
        if (error.response) {
            console.error("响应状态码：", error.response.status);
            console.error("响应头：", error.response.headers);
        }
    }
}

// 执行函数
fetchETFData();
