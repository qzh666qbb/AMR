"use strict";

const T = require("./theme");
const { C, FONT, W, M } = T;

function add(pptx) {
  // ---------------- 36 SECTION ----------------
  T.section(
    pptx, "03", "跨方法与第二篇",
    "把句界审计从 SWAN 扩展到五个句级方法；再把“检测”换成“写入—读回”，检查语义载体是否真的能承载可恢复消息。两条线都只做同口径比较，不借用彼此的数字。",
    ["五方法拆合：同批次、同分母、同阈值口径", "P2：16 个实验、四类终态与通道审计定位", "所有负结果保留原始含义，不做包装"],
    36
  );

  // ---------------- 37 FIVE-METHOD SPLIT/MERGE ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "CROSS-METHOD ｜ SPLIT & MERGE", "五方法拆合：同一操作，不同方向", "每格为“检出数/已评分正例；误报数/已评分人类参照”，阈值保持原始值");
    const rows = [
      ["方法", "原始文本", "合并前两句", "拆分最长句", "相对原始的关键变化"],
      ["SemStamp", "69/100；4/100", "60/100；12/100", "61/100；8/100", "合并 −9pp / +8pp；拆分 −8pp / +4pp"],
      ["SwordStamp（整句）", "86/100；2/100", "81/100；2/100", "80/98（81.63%）；2/100", "合并 −5pp；拆分 −4.37pp；FPR 不变"],
      ["SAMark", "62/100；4/100", "62/100；4/100", "55/100；5/100", "合并不变；拆分 −7pp / +1pp"],
      ["PMark online", "100/100；4/100", "未运行", "未运行", "拆合条件缺失，不能纳入完整排名"],
      ["AliMark", "68/100；4/100", "70/100；4/100", "49/100；7/100", "合并 +2pp；拆分 −19pp / +3pp"],
    ];
    T.table(s, rows, {
      y: 1.60, fontSize: 9.4, rowH: 0.43,
      colW: [2.05, 1.80, 1.90, 2.30, 4.04],
      align: ["left", "center", "center", "center", "left"],
    });

    const cards = [
      {
        title: "SemStamp：TPR 与 FPR 同向恶化",
        body: "合并/拆分后检出下降，同时人类参照误报上升；不能把下降单独归因于表示或邻居状态。",
        accent: C.BRICK, fill: C.BRICK_L,
      },
      {
        title: "AliMark：方向相反",
        body: "合并 +2pp、拆分 −19pp；缺少关闭重构的配对消融，+2pp 不能当作模块的确定增益。",
        accent: C.AMBER, fill: C.AMBER_L,
      },
      {
        title: "SwordStamp / PMark：覆盖不全",
        body: "SwordStamp 拆分缺 2 篇（原文仅两句）；PMark 拆合未运行；不能做完整五方法排名。",
        accent: C.TEAL, fill: C.TEAL_L,
      },
    ];
    cards.forEach((c, i) => {
      const x = M + i * 4.06;
      T.card(s, x, 4.36, 3.86, 1.42, { fill: c.fill, line: c.fill });
      s.addText(c.title, {
        x: x + 0.18, y: 4.46, w: 3.5, h: 0.26,
        fontFace: FONT, fontSize: 10.2, bold: true, color: c.accent, margin: 0,
      });
      s.addText(c.body, {
        x: x + 0.18, y: 4.78, w: 3.5, h: 0.88,
        fontFace: FONT, fontSize: 9.0, color: C.INK, margin: 0, lineSpacingMultiple: 1.16,
      });
    });
    T.source(s, "来源：综合论文 表 8；表 8 条件分母核验；Qwen2.5-3B-Instruct × C4，每方法 100 正例 + 100 人类参照。");
    T.takeaway(s, "句界干预不是单向攻击：同一操作会同时改变 TPR 与 FPR，方法间方向也不一致；本表只能作为机制诊断。");
    T.footer(s, 37);
  }

  // ---------------- 38 LIMITS ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "CROSS-METHOD ｜ WHAT IT DOES NOT SHOW", "五方法诊断能说什么，不能说什么", "同一批生成文本、同一分母口径，但仍不是独立人类测试误报");
    const stats = [
      ["100 + 100", "每方法正例与人类参照", "同生成批次、同截断规则"],
      ["95%", "经验阈值", "同一批 100 篇人类参照的分位"],
      ["5", "参与方法", "SemStamp、SwordStamp、SAMark、PMark、AliMark"],
    ];
    stats.forEach((d, i) => {
      T.stat(s, M + i * 4.06, 1.56, 3.86, 1.16, {
        label: d[1], value: d[0], note: d[2],
        accent: i === 1 ? C.AMBER : C.TEAL, valueSize: 23,
      });
    });

    T.card(s, M, 2.98, 5.9, 2.98, { fill: C.GREEN_L, line: C.GREEN_L });
    s.addText("可以支持", {
      x: M + 0.2, y: 3.08, w: 3.0, h: 0.3,
      fontFace: FONT, fontSize: 13, bold: true, color: C.GREEN, margin: 0,
    });
    T.bullets(s, [
      "句界合并/拆分会在固定阈值下改变检出与误报；",
      "SemStamp 的合并与拆分均出现 TPR 下降、FPR 上升；",
      "AliMark 的合并与拆分方向不同，说明方法设计会影响响应；",
      "结果可复现到逐行分母，SwordStamp 80/98 可解释。",
    ], M + 0.2, 3.46, 5.48, 2.3, { fontSize: 10.4, spaceAfter: 9 });

    T.card(s, M + 6.19, 2.98, 5.9, 2.98, { fill: C.BRICK_L, line: C.BRICK_L });
    s.addText("不能支持", {
      x: M + 6.39, y: 3.08, w: 3.0, h: 0.3,
      fontFace: FONT, fontSize: 13, bold: true, color: C.BRICK, margin: 0,
    });
    T.bullets(s, [
      "不能把经验 FPR 当作独立人类测试 FPR；",
      "不能做五方法绝对排名：生成器、编码器、长度、回退规则不同；",
      "不能把 PMark 100/100 当作方法优势：文本来源不同，拆合未运行；",
      "不能声称因果机制分解或统计显著；",
      "不能把 z 分数跨方法直接比较。",
    ], M + 6.39, 3.46, 5.48, 2.3, { fontSize: 10.4, spaceAfter: 7 });

    T.source(s, "口径：阈值按 5% 目标误报率校准，FPR 为同一校准集的经验比例；平均输入单元数不等于有效计分次数。");
    T.takeaway(s, "这张表回答“句界是否值得审计”，不回答“哪个方法最好”。");
    T.footer(s, 38);
  }

  // ---------------- 39 P2 PROBLEM ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "P2 ｜ SEMANTIC MESSAGE READBACK", "第二篇的问题：语义载体能否承载可恢复消息", "从“检测文本是否带水印”换成“消息能否被盲读回”");
    T.card(s, M, 1.56, W - 2 * M, 0.72, { fill: C.INK, line: C.INK });
    s.addText("写入端把消息映射到语义结构；读回端只拿文本，重建候选、定位证据、判决码字，最后要求完整消息唯一恢复。", {
      x: M + 0.2, y: 1.56, w: W - 2 * M - 0.4, h: 0.72,
      fontFace: FONT, fontSize: 10.8, color: "D6E2EC", valign: "middle", margin: 0,
    });

    const steps = [
      ["消息 m", "8-bit / 16-bit 码字"],
      ["写入载体", "AMR / 事件 / 结构约束"],
      ["受控复述", "保持语义、改变表面"],
      ["盲读回", "解析、候选、证据对齐"],
      ["完整恢复", "码字判决 + 唯一消息"],
    ];
    steps.forEach((st, i) => {
      const x = M + i * 2.46;
      T.card(s, x, 2.54, 2.18, 1.24, { fill: i === 4 ? C.TEAL : C.CARD, line: i === 4 ? C.TEAL : C.LINE });
      s.addText(st[0], {
        x: x + 0.14, y: 2.66, w: 1.9, h: 0.3,
        fontFace: FONT, fontSize: 11, bold: true, color: i === 4 ? C.WHITE : C.INK, margin: 0,
      });
      s.addText(st[1], {
        x: x + 0.14, y: 3.00, w: 1.9, h: 0.62,
        fontFace: FONT, fontSize: 8.6, color: i === 4 ? "D6E2EC" : C.MUTED, margin: 0, lineSpacingMultiple: 1.12,
      });
      if (i < 4) {
        s.addText("→", {
          x: x + 2.18, y: 2.98, w: 0.28, h: 0.3,
          fontFace: FONT, fontSize: 14, bold: true, color: C.TEAL, align: "center", margin: 0,
        });
      }
    });

    const stats = [
      ["完整消息恢复", "0", "/12", "W / E1 / C × 四条件", C.BRICK],
      ["W 复述顺序胜率", "77.48", "%", "区间 [66.63, 87.10]", C.AMBER],
      ["码本", "256", "个 H8", "汉明距 3、编辑距 2", C.TEAL],
    ];
    stats.forEach((d, i) => {
      T.stat(s, M + i * 4.06, 4.06, 3.86, 1.30, {
        label: d[0], value: d[1], unit: d[2], note: d[3],
        accent: d[4], valueSize: 28,
      });
    });

    T.source(s, "规则：排序胜率不能替代完整消息恢复；模型/助手评审不等于独立真人真值；不借用第一篇检测端数字。");
    T.note(s, "关键难点：语义等价不是字符串等价；解析错误会产生自洽的错图；候选排序与码字判决不是同一件事。", M, 5.52, W - 2 * M, { h: 0.34, fontSize: 9.4, color: C.INK });
    T.takeaway(s, "第二篇现在不是“新水印方法已成立”，而是一份可复用的通道诊断与负结果。", C.AMBER, C.AMBER_L);
    T.footer(s, 39);
  }

  // ---------------- 40 P2 MATRIX ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "P2 ｜ TERMINAL STATES", "16 个实验的终态：排序有信号，恢复未建立", "每个端点独立判定，不用一个成功覆盖另一个失败");
    const rows = [
      ["端点", "结果", "判定"],
      ["必要结构门", "cycle1 16/24；cycle2 19/24（门 ≥ 20/24）", "No-Go"],
      ["完整消息恢复", "W / E1 / C × 四条件，各 0/12", "未建立"],
      ["W 复述排序", "顺序胜率 77.48% [66.63, 87.10]；等频唯一第一 0/12", "仅排序信号"],
      ["多尺度复评", "attention 22.97% vs gate 28.93%，差 −5.96pp", "无稳定增益"],
      ["事实载体", "v1 83/96；v2 96/96（模型）；v3 192/192；v4 93/192", "分层通过 / 读回未过"],
      ["码本与 ECC", "256 个 H8 码字，汉明距 3、编辑距 2", "算术核验 / 收益未测"],
      ["来源认证", "60 项文档检查；未创建密钥、未运行", "未执行"],
    ];
    T.table(s, rows, {
      y: 1.60, fontSize: 9.2, rowH: 0.52,
      colW: [2.35, 7.40, 2.34],
      align: ["left", "left", "center"],
    });
    T.note(s, "判定规则：必要结构门低于 20/24 即冻结旧版本 No-Go；完整恢复 0/12 不等于“真实成功率必然为零”，只表示当前协议下未达到。", M, 5.90, W - 2 * M, { h: 0.42, fontSize: 9.0 });
    T.takeaway(s, "P2 的价值在诊断：它把“读不回来”拆成结构门、排序、完整恢复、事实载体与码本五个可检查环节。", C.AMBER, C.AMBER_L);
    T.footer(s, 40);
  }

  // ---------------- 41 P2 MULTI-SCALE & FACT ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "P2 ｜ MULTI-SCALE & FACT CARRIER", "多尺度融合没有稳定增益，事实载体只完成分层", "从“总分”拆到“排序、对应、读出”三个环节");

    T.card(s, M, 1.56, 5.85, 2.16, { fill: C.CARD, line: C.LINE });
    s.addText("多尺度排序（84 行开发集）", {
      x: M + 0.2, y: 1.66, w: 5.3, h: 0.26,
      fontFace: FONT, fontSize: 10.8, bold: true, color: C.INK, margin: 0,
    });
    const bars = [
      ["gate", 0.2893, "28.93%", C.TEAL],
      ["attention", 0.2297, "22.97%", C.AMBER],
    ];
    bars.forEach((b, i) => {
      const yy = 2.02 + i * 0.50;
      s.addText(b[0], {
        x: M + 0.2, y: yy, w: 0.95, h: 0.22,
        fontFace: FONT, fontSize: 8.6, color: C.MUTED, margin: 0,
      });
      s.addShape("roundRect", {
        x: M + 1.18, y: yy + 0.02, w: 3.55, h: 0.18,
        fill: { color: C.WHITE }, line: { color: C.LINE, width: 0.5 }, rectRadius: 0.04,
      });
      s.addShape("roundRect", {
        x: M + 1.18, y: yy + 0.02, w: 3.55 * (b[1] / 0.35), h: 0.18,
        fill: { color: b[3] }, line: { color: b[3], width: 0 }, rectRadius: 0.04,
      });
      s.addText(b[2], {
        x: M + 4.82, y: yy - 0.02, w: 0.8, h: 0.24,
        fontFace: FONT, fontSize: 9.2, bold: true, color: b[3], margin: 0,
      });
    });
    s.addText("六个尺度简单平均高于单尺度 S6；复杂 attention 融合没有稳定超过 gate；六个独立文档校准来源不足以估计 1%/5% 工作点。", {
      x: M + 0.2, y: 3.06, w: 5.45, h: 0.58,
      fontFace: FONT, fontSize: 8.7, color: C.INK, margin: 0, lineSpacingMultiple: 1.14,
    });

    T.card(s, M + 6.05, 1.56, 6.04, 2.16, { fill: C.CARD, line: C.LINE });
    s.addText("事实对应 A0/A1（84 行、23,229 对）", {
      x: M + 6.25, y: 1.66, w: 5.5, h: 0.26,
      fontFace: FONT, fontSize: 10.8, bold: true, color: C.INK, margin: 0,
    });
    const mini = [
      ["A1 = A0", "73"], ["A1 更低", "11"], ["A1 更高", "0"], ["模型复审", "39/84"],
    ];
    mini.forEach((d, i) => {
      const x = M + 6.25 + i * 1.38;
      s.addText(d[1], {
        x, y: 2.00, w: 1.24, h: 0.34,
        fontFace: FONT, fontSize: 17, bold: true, color: i === 2 ? C.BRICK : C.TEAL, margin: 0,
      });
      s.addText(d[0], {
        x, y: 2.36, w: 1.24, h: 0.2,
        fontFace: FONT, fontSize: 7.8, color: C.MUTED, margin: 0,
      });
    });
    s.addText("在所用短文本、固定统计量与对应规则下，增加自动对应没有提高现有分数；仍缺独立语义标签与真人事实清单。", {
      x: M + 6.25, y: 2.68, w: 5.55, h: 0.72,
      fontFace: FONT, fontSize: 8.7, color: C.INK, margin: 0, lineSpacingMultiple: 1.14,
    });

    const rows = [
      ["事实载体版本", "主结果", "解释", "边界"],
      ["v1", "严格 83/96", "事后 88–89/96 不追认过门", "真人确认 0"],
      ["v2", "模型 96/96", "13 组复述完全不变", "真人确认未完成"],
      ["v3", "原 AMR 192/192", "172 结构合格、20 排除", "当版未完成图事实读出"],
      ["v4", "图事实读出 93/192（48.44%）", "开发一致", "正式归因 0/192；非真人金标准"],
    ];
    T.table(s, rows, {
      y: 3.88, fontSize: 9.0, rowH: 0.42,
      colW: [2.20, 3.30, 3.40, 3.19],
      align: ["left", "left", "left", "left"],
    });
    T.source(s, "口径：模型/助手评审不等于独立真人真值；事后口径不追认冻结门；图事实读出不是真人金标准。");
    T.takeaway(s, "P2 的可用资产是“分层诊断”，不是“载体已经可靠”：排序、对应、读出必须分别过门。", C.AMBER, C.AMBER_L);
    T.footer(s, 41);
  }

  // ---------------- 42 P2 CONCLUSION ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "P2 ｜ BOTTOM LINE", "P2 结论：通道审计草稿，不是已成立的方法", "把可以说的、不能说的与下一步分开");
    const cols = [
      {
        title: "已建立",
        fill: C.GREEN_L, accent: C.GREEN,
        items: [
          "写入接受与回退会显著影响原始检出：0–30% 回退 51/51 检出，>30% 回退 36.7%；",
          "顺序/排序存在可测信号：W 复述顺序胜率 77.48%；",
          "事实载体分层与码本算术可核验：v3 192/192、256 个 H8 码字。",
        ],
      },
      {
        title: "未建立",
        fill: C.BRICK_L, accent: C.BRICK,
        items: [
          "完整消息唯一恢复：各 0/12；",
          "等频条件下唯一第一：0/12；",
          "独立真人语义真值；",
          "来源认证 / 伪造测试；",
          "ECC 的实际恢复收益。",
        ],
      },
      {
        title: "下一步（若继续）",
        fill: C.TEAL_L, accent: C.TEAL,
        items: [
          "先建立可验证语义载体，再验证盲序列解码；",
          "损失分解到解析、分类、定位；",
          "序列模型与层次注意力对比；",
          "在新数据上验证完整消息恢复；",
          "明确标注模型/API 评审来源。",
        ],
      },
    ];
    cols.forEach((c, i) => {
      const x = M + i * 4.06;
      T.card(s, x, 1.58, 3.86, 3.58, { fill: c.fill, line: c.fill });
      s.addText(c.title, {
        x: x + 0.2, y: 1.70, w: 3.4, h: 0.3,
        fontFace: FONT, fontSize: 12.5, bold: true, color: c.accent, margin: 0,
      });
      T.bullets(s, c.items, x + 0.2, 2.12, 3.46, 2.9, { fontSize: 9.8, spaceAfter: 7 });
    });
    T.card(s, M, 5.34, W - 2 * M, 0.66, { fill: C.INK, line: C.INK });
    s.addText("使用规则：不借第一篇数字；排序 ≠ 恢复；模型评审 ≠ 真人；事后口径不追认；方法主张必须等完整端点。", {
      x: M + 0.2, y: 5.34, w: W - 2 * M - 0.4, h: 0.66,
      fontFace: FONT, fontSize: 9.8, color: "D6E2EC", valign: "middle", margin: 0,
    });
    T.takeaway(s, "在完整恢复与独立语义真值建立前，P2 不进入方法主张；保留其通道诊断与负结果价值。", C.AMBER, C.AMBER_L);
    T.footer(s, 42);
  }

  // ---------------- 43 SECTION ----------------
  T.section(
    pptx, "04", "当前主线与工程体系",
    "把句界从“攻击变量”变成“候选检索约束”：句向量负责找候选，严格 AMR 同构负责验证事实，官方 Bank 负责最终打分；同时把证据工程做成可复现资产。",
    ["句向量 + AMR 三臂复评：6,090 行基准", "运行状态、评审来源与最终指标边界", "投稿裁决、交付物与下一步优先级"],
    43
  );

  // ---------------- 44 ARCHITECTURE ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "CURRENT MAINLINE ｜ ARCHITECTURE", "当前主线：用句向量找候选，用 AMR 验证事实", "输入只有待测文本、冻结模型和目标 Bank；不依赖原始水印文本、句界或注入位置");
    const row1 = [
      ["待测文本", "clean / joined / split 条件"],
      ["多尺度 AMR 观测", "词窗 + 表面句界候选"],
      ["事件描述", "谓词、角色、数值、否定"],
      ["MiniLM 编码", "事件与候选句向量"],
      ["Top-4 候选", "余弦相似度 ≥ 0.35"],
    ];
    const row2 = [
      ["精确多重图同构", "带标签、保方向、保重入"],
      ["事实去重", "同事实/同图/同片段不重复"],
      ["候选自身 AMR", "不转移查询图的高分"],
      ["官方 Bank S2Match", "normalize → template → score"],
      ["统计量 T", "每篇一个文档分数"],
    ];
    [row1, row2].forEach((row, r) => {
      const y = 1.62 + r * 1.42;
      row.forEach((b, i) => {
        const x = M + i * 2.43;
        T.card(s, x, y, 2.20, 1.05, {
          fill: r === 1 && i === 4 ? C.TEAL : C.WHITE,
          line: r === 1 && i === 4 ? C.TEAL : C.LINE,
        });
        s.addText(b[0], {
          x: x + 0.13, y: y + 0.11, w: 1.94, h: 0.28,
          fontFace: FONT, fontSize: 9.6, bold: true,
          color: r === 1 && i === 4 ? C.WHITE : C.INK, margin: 0,
        });
        s.addText(b[1], {
          x: x + 0.13, y: y + 0.42, w: 1.94, h: 0.52,
          fontFace: FONT, fontSize: 8.0,
          color: r === 1 && i === 4 ? "D6E2EC" : C.MUTED,
          margin: 0, lineSpacingMultiple: 1.12,
        });
        if (i < 4) {
          s.addText("→", {
            x: x + 2.20, y: y + 0.38, w: 0.23, h: 0.26,
            fontFace: FONT, fontSize: 12, bold: true, color: C.TEAL, align: "center", margin: 0,
          });
        }
      });
    });
    s.addText("↓", {
      x: 12.18, y: 2.70, w: 0.30, h: 0.30,
      fontFace: FONT, fontSize: 15, bold: true, color: C.TEAL, align: "center", margin: 0,
    });

    T.card(s, M, 4.42, W - 2 * M, 0.66, { fill: C.INK, line: C.INK });
    s.addText("Score-blind selection：候选选择阶段不读 Bank 分数；只有选中的证据图进入官方评分；无证据则 abstain，但仍保留在完整分母。", {
      x: M + 0.2, y: 4.42, w: W - 2 * M - 0.4, h: 0.66,
      fontFace: FONT, fontSize: 9.8, color: "D6E2EC", valign: "middle", margin: 0,
    });

    const facts = [
      ["预算 24", "候选生成几何预算；记录枚举、截断与遗漏"],
      ["beam 0", "仅用无告警、图与往返检查有效的 AMR"],
      ["FP32 / batch 8", "无静默截断；编码器数值重放检查"],
      ["三臂", "amr_only / embedding_amr / embedding_without_relation"],
    ];
    facts.forEach((f, i) => {
      const x = M + i * 3.06;
      T.card(s, x, 5.30, 2.86, 0.86, { fill: C.CARD, line: C.LINE });
      s.addText(f[0], {
        x: x + 0.15, y: 5.38, w: 2.56, h: 0.24,
        fontFace: FONT, fontSize: 9.4, bold: true, color: C.TEAL, margin: 0,
      });
      s.addText(f[1], {
        x: x + 0.15, y: 5.64, w: 2.56, h: 0.44,
        fontFace: FONT, fontSize: 7.9, color: C.MUTED, margin: 0, lineSpacingMultiple: 1.1,
      });
    });
    T.takeaway(s, "这条线不是“官方 SWAN detector”，而是一个需要整体重新校准的融合原型。");
    T.footer(s, 44);
  }

  // ---------------- 45 ARMS & PROTOCOL ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "CURRENT MAINLINE ｜ ARMS & PROTOCOL", "三臂对照、统计量与冻结协议", "所有臂共用候选、解析准入、Bank 与去重；只改变候选选择与对应核验");
    const rows = [
      ["输出键", "候选选择", "最终证据"],
      ["amr_only", "共同合格候选中按固定规则", "候选自身 AMR 的 Bank 分数"],
      ["embedding_amr", "句向量检索 + AMR 对应", "候选自身 AMR 的 Bank 分数"],
      ["embedding_without_relation", "检索后关闭对应核验", "相同去重后的 Bank 分数"],
    ];
    T.table(s, rows, {
      x: M, y: 1.58, w: 7.30, fontSize: 9.2, rowH: 0.54,
      colW: [2.55, 2.45, 2.30],
      align: ["left", "left", "left"],
    });

    T.card(s, M + 7.55, 1.58, 4.54, 2.24, { fill: C.INK, line: C.INK });
    s.addText("文档统计量", {
      x: M + 7.75, y: 1.68, w: 2.0, h: 0.24,
      fontFace: FONT, fontSize: 9.0, bold: true, color: C.TEAL, charSpacing: 1.2, margin: 0,
    });
    s.addText("T = [ Σ g∈U ( max b∈B s(g,b) − 0.65 ) ] / √|U|", {
      x: M + 7.75, y: 2.00, w: 4.14, h: 0.72,
      fontFace: FONT, fontSize: 12.2, bold: true, color: C.WHITE, margin: 0, lineSpacingMultiple: 1.2,
    });
    s.addText("U：固定规则选出的去重图集合；B：目标 Bank；s：官方 S2Match 分数；0.65：基线。向量相似度不进入 T；U 为空 → statistic null / abstain。", {
      x: M + 7.75, y: 2.80, w: 4.14, h: 0.9,
      fontFace: FONT, fontSize: 8.0, color: "C9D6E2", margin: 0, lineSpacingMultiple: 1.14,
    });

    const protocol = [
      ["6,090 行基准", "3,000 校准 + 3,090 测试"],
      ["0 重叠", "校准/测试来源隔离"],
      ["每臂独立校准", "阈值不跨臂借用"],
      ["完整分母", "失败/空文本仍计入，abstain 不删除"],
    ];
    protocol.forEach((p, i) => {
      const x = M + i * 3.06;
      T.card(s, x, 4.06, 2.86, 1.30, { fill: C.CARD, line: C.LINE });
      s.addText(p[0], {
        x: x + 0.16, y: 4.16, w: 2.54, h: 0.28,
        fontFace: FONT, fontSize: 10.2, bold: true, color: C.TEAL, margin: 0,
      });
      s.addText(p[1], {
        x: x + 0.16, y: 4.50, w: 2.54, h: 0.72,
        fontFace: FONT, fontSize: 8.6, color: C.INK, margin: 0, lineSpacingMultiple: 1.14,
      });
    });

    T.card(s, M, 5.56, W - 2 * M, 0.62, { fill: C.AMBER_L, line: C.AMBER_L });
    s.addText("冻结项：输入、Bank、解析器、编码器、FP32、batch=8、S2Match 规则、α=0.05 均未改；不导入旧 AMR cache，不按分数筛选。", {
      x: M + 0.2, y: 5.56, w: W - 2 * M - 0.4, h: 0.62,
      fontFace: FONT, fontSize: 9.2, color: C.INK, valign: "middle", margin: 0,
    });
    T.takeaway(s, "三臂回答的是“句向量检索与关系核验各自贡献什么”，不是“新方法已经优于官方 SWAN”。");
    T.footer(s, 45);
  }

  // ---------------- 46 RUN STATUS ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "CURRENT MAINLINE ｜ RUN STATUS", "运行状态：六次运行，逐次收紧 guard，一次续跑", "所有停止都保留审计；最终指标必须等 TEST_COMPLETE");
    const runs = [
      ["01", "预检前停止", "未开始推理，耗时未测"],
      ["02", "校准 65 行", "RuntimeError halt"],
      ["03", "校准 65 行", "显存 81.48% > 80% 门"],
      ["04", "校准 2,385/3,000", "penman.layout 告警 → fail-closed，未接触测试"],
      ["05", "从 0 重启 33 行", "被“从 2,385 续跑”取代"],
      ["06", "续跑", "逐行 SHA 结转 2,385 行；18,459 个观测硬链接并重新封存"],
    ];
    runs.forEach((r, i) => {
      const y = 1.60 + i * 0.55;
      s.addText(r[0], {
        x: M, y: y + 0.02, w: 0.36, h: 0.24,
        fontFace: FONT, fontSize: 8.6, bold: true, color: C.TEAL, margin: 0,
      });
      s.addText(r[1], {
        x: M + 0.42, y: y - 0.01, w: 1.85, h: 0.26,
        fontFace: FONT, fontSize: 9.4, bold: true, color: C.INK, margin: 0,
      });
      s.addText(r[2], {
        x: M + 2.32, y: y - 0.01, w: 4.05, h: 0.46,
        fontFace: FONT, fontSize: 8.4, color: C.MUTED, margin: 0, lineSpacingMultiple: 1.08,
      });
      s.addShape("rect", {
        x: M, y: y + 0.48, w: 6.40, h: 0.006,
        fill: { color: C.LINE }, line: { color: C.LINE, width: 0 },
      });
    });

    s.addText("90 条 API 评审（deepseek-flash）", {
      x: M + 6.75, y: 1.58, w: 5.3, h: 0.24,
      fontFace: FONT, fontSize: 10.0, bold: true, color: C.INK, margin: 0,
    });
    const rows = [
      ["条件", "all_pass", "coherent", "plausible", "natural"],
      ["clean", "18/30", "18/30", "22/30", "21/30"],
      ["joined", "1/30", "8/30", "21/30", "1/30"],
      ["split", "0/30", "0/30", "8/30", "0/30"],
    ];
    T.table(s, rows, {
      x: M + 6.75, y: 1.94, w: 5.34, fontSize: 8.8, rowH: 0.40,
      colW: [1.10, 1.06, 1.06, 1.06, 1.06],
      align: ["left", "center", "center", "center", "center"],
    });
    s.addText("provider_model；no_filtering=true；成本 $0.013041；分母 90。这是模型评审，不是真人评审。", {
      x: M + 6.75, y: 3.70, w: 5.30, h: 0.56,
      fontFace: FONT, fontSize: 8.2, color: C.MUTED, margin: 0, lineSpacingMultiple: 1.12,
    });

    T.card(s, M, 5.06, W - 2 * M, 0.62, { fill: C.AMBER_L, line: C.AMBER_L });
    s.addText("阶段状态：据 11-05 服务器观测，校准 3,000 行已封存；测试 3,090 行推进至 99.4%，最终 TEST_COMPLETE 与三臂 FPR/TPR 尚未在本地确认。", {
      x: M + 0.2, y: 5.06, w: W - 2 * M - 0.4, h: 0.62,
      fontFace: FONT, fontSize: 9.2, color: C.INK, valign: "middle", margin: 0,
    });
    T.note(s, "报告纪律：状态仍显示 scoring in progress、terminal marker 为空或 closure=false 时，不提前宣称 final metrics。", M, 5.80, W - 2 * M, { h: 0.3, fontSize: 8.6 });
    T.takeaway(s, "当前只能报告进度、guard 与评审结果；最终三臂指标以服务器终态产物为准。");
    T.footer(s, 46);
  }

  // ---------------- 47 EVIDENCE ENGINEERING ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "EVIDENCE ENGINEERING", "证据工程：让每个结论都能回到文件", "SHA、fail-closed、重放一致、数据隔离与公开边界");
    const cards = [
      {
        title: "行级 SHA 与断点续跑",
        items: ["2,385 行逐行文件哈希结转", "18,459 个观测硬链接并重新封存", "尾部 3 行重解析、重评分"],
      },
      {
        title: "fail-closed",
        items: ["归一化告警不静默跳过", "第 4 次运行在 2,385 行停止", "修订另立版本，旧 Stop 保留"],
      },
      {
        title: "重放一致",
        items: ["三臂、候选、证据、排除项一致", "pair 结构精确一致", "相似度漂移 ≤ 1e-4"],
      },
      {
        title: "数值与资源",
        items: ["FP32、双重放、无静默截断", "显存门 80%；65 行时 81.48% 停止", "batch=8；资源预检 Go 才启动"],
      },
      {
        title: "数据隔离",
        items: ["校准/测试零重叠", "测试从 0 行全新推理", "阈值只在完整 3,000 行重算"],
      },
      {
        title: "公开边界",
        items: ["公开：claim registry、聚合摘要、SHA manifest、脚本、版本元数据", "排除：封存原文/生成文本、凭据、本地配置、第三方 payload"],
      },
    ];
    cards.forEach((c, i) => {
      const col = i % 3;
      const row = Math.floor(i / 3);
      const x = M + col * 4.06;
      const y = 1.56 + row * 2.10;
      T.card(s, x, y, 3.86, 1.94, { fill: C.WHITE, line: C.LINE });
      s.addShape("rect", {
        x, y, w: 0.05, h: 1.94,
        fill: { color: i === 5 ? C.BRICK : C.TEAL }, line: { color: i === 5 ? C.BRICK : C.TEAL, width: 0 },
      });
      s.addText(c.title, {
        x: x + 0.18, y: y + 0.12, w: 3.5, h: 0.28,
        fontFace: FONT, fontSize: 10.6, bold: true, color: i === 5 ? C.BRICK : C.INK, margin: 0,
      });
      T.bullets(s, c.items, x + 0.18, y + 0.48, 3.5, 1.36, { fontSize: 8.9, spaceAfter: 5 });
    });
    T.note(s, "原则：先封存，再修复；先审计，再报告。任何“看起来合理”的跳过都要有独立版本与审计记录。", M, 5.82, W - 2 * M, { h: 0.32, fontSize: 9.2, color: C.INK });
    T.takeaway(s, "可复现性不是“再跑一次”，而是每个数字都能定位到输入 SHA、运行版本与终态审计。");
    T.footer(s, 47);
  }

  // ---------------- 48 SUBMISSION ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "SUBMISSION ｜ DECISION", "投稿裁决：TMLR 是唯一同行评审目标", "把“能投什么”与“不能宣称什么”写成明确状态");
    const rows = [
      ["内部技术报告", "现有证据链完整，可作为内部结项", "Go", C.GREEN, C.GREEN_L],
      ["主会立即投稿", "条件审计 + 精确评估不足以支撑主会强主张", "No-Go", C.BRICK, C.BRICK_L],
      ["TMLR", "唯一同行评审目标；按 audit / reproducibility 定位准备", "Conditional-Go", C.AMBER, C.AMBER_L],
      ["Audit / reproducibility short paper", "需补独立人类测试 FPR 与可复现包", "Conditional-Go", C.AMBER, C.AMBER_L],
    ];
    rows.forEach((r, i) => {
      const y = 1.58 + i * 0.64;
      T.card(s, M, y, W - 2 * M, 0.54, { fill: i % 2 === 0 ? C.CARD : C.WHITE, line: C.LINE });
      s.addText(r[0], {
        x: M + 0.2, y, w: 3.6, h: 0.54,
        fontFace: FONT, fontSize: 10.2, bold: true, color: C.INK, valign: "middle", margin: 0,
      });
      s.addText(r[1], {
        x: M + 3.95, y, w: 6.6, h: 0.54,
        fontFace: FONT, fontSize: 8.9, color: C.MUTED, valign: "middle", margin: 0,
      });
      T.chip(s, M + 10.60, y + 0.11, 1.45, r[2], { fill: r[4], color: r[3], h: 0.32, fontSize: 8.2 });
    });

    T.card(s, M, 4.28, 5.9, 1.08, { fill: C.BRICK_L, line: C.BRICK_L });
    s.addText("不做", {
      x: M + 0.18, y: 4.36, w: 1.2, h: 0.24,
      fontFace: FONT, fontSize: 10.4, bold: true, color: C.BRICK, margin: 0,
    });
    s.addText("不做 v19；不拆两篇；不把 Stop 包装成成功；不用 post-hoc 口径追认；不把 certified resegmentation 记为 SWAN Branch C 证据。", {
      x: M + 0.18, y: 4.64, w: 5.54, h: 0.62,
      fontFace: FONT, fontSize: 8.8, color: C.INK, margin: 0, lineSpacingMultiple: 1.14,
    });

    T.card(s, M + 6.19, 4.28, 5.9, 1.08, { fill: C.CARD, line: C.LINE });
    s.addText("交付物", {
      x: M + 6.37, y: 4.36, w: 1.2, h: 0.24,
      fontFace: FONT, fontSize: 10.4, bold: true, color: C.TEAL, margin: 0,
    });
    s.addText("README / 叙事.md / CLAIM_EVIDENCE_MATRIX / 第一篇摘要 / 综合论文正文 / SUBMISSION_DECISION / embedding_amr 说明 / P2 README / 本 PPT", {
      x: M + 6.37, y: 4.64, w: 5.54, h: 0.62,
      fontFace: FONT, fontSize: 8.4, color: C.INK, margin: 0, lineSpacingMultiple: 1.14,
    });

    T.card(s, M, 5.54, W - 2 * M, 0.64, { fill: C.INK, line: C.INK });
    s.addText("提交前最后一道门：任何 future detection-flow change 必须整体重新校准，并报告独立人类测试 FPR。", {
      x: M + 0.2, y: 5.54, w: W - 2 * M - 0.4, h: 0.64,
      fontFace: FONT, fontSize: 10.0, color: "D6E2EC", valign: "middle", margin: 0,
    });
    T.takeaway(s, "现在能提交的是一篇边界清楚的审计论文；不是一个“已攻破”或“已防住”的故事。");
    T.footer(s, 48);
  }

  // ---------------- 49 CLOSING ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "CLOSING", "五条经验与下一步", "以及一页可以带走的结论");
    const lessons = [
      ["先证明“测得到”，再谈“防得住”", "写入、检测与认证是三件事，不能互相替代。"],
      ["Stop 是资产，不是失败", "每次停止都缩小了下一次假设，旧终态不追溯改写。"],
      ["完整分母、独立校准、fail-closed 是底线", "不静默补样，不按分数筛样本，不借用旧 cache。"],
      ["排序信号 ≠ 完整恢复；模型评审 ≠ 真人真值", "端点必须唯一，来源必须标注。"],
      ["跨方法比较要同批次、同分母、同阈值口径", "否则差异可能来自生成器或来源，而不是方法。"],
    ];
    lessons.forEach((l, i) => {
      const y = 1.58 + i * 0.86;
      s.addShape("ellipse", {
        x: M, y: y + 0.04, w: 0.34, h: 0.34,
        fill: { color: C.TEAL }, line: { color: C.TEAL, width: 0 },
      });
      s.addText(String(i + 1), {
        x: M, y: y + 0.04, w: 0.34, h: 0.34,
        fontFace: FONT, fontSize: 9.5, bold: true, color: C.WHITE,
        align: "center", valign: "middle", margin: 0,
      });
      s.addText(l[0], {
        x: M + 0.48, y: y - 0.02, w: 6.0, h: 0.28,
        fontFace: FONT, fontSize: 11.0, bold: true, color: C.INK, margin: 0,
      });
      s.addText(l[1], {
        x: M + 0.48, y: y + 0.30, w: 6.0, h: 0.42,
        fontFace: FONT, fontSize: 8.8, color: C.MUTED, margin: 0, lineSpacingMultiple: 1.1,
      });
    });

    T.card(s, M + 6.85, 1.58, 5.24, 4.30, { fill: C.CARD, line: C.LINE });
    s.addText("下一步（按优先级）", {
      x: M + 7.05, y: 1.70, w: 4.8, h: 0.28,
      fontFace: FONT, fontSize: 11.0, bold: true, color: C.TEAL, margin: 0,
    });
    T.bullets(s, [
      "等 embedding_amr 终态；只在 TEST_COMPLETE 后报告三臂指标；",
      "若 Go：补独立测试与条件 FPR；若 No-Go：回到候选与对应规则；",
      "P2 暂停方法主张，保留通道审计与诊断工具；",
      "TMLR 写作只使用已裁决主张；公开包先过脱敏与 SHA 清单。",
    ], M + 7.05, 2.12, 4.80, 1.9, { fontSize: 9.8, spaceAfter: 12 });

    s.addText("建议讨论", {
      x: M + 7.05, y: 4.18, w: 2.0, h: 0.26,
      fontFace: FONT, fontSize: 9.4, bold: true, color: C.AMBER, margin: 0,
    });
    T.bullets(s, [
      "第一篇是否正式收口为“条件审计 + 精确评估”？",
      "embedding_amr 终态若 No-Go，优先级回到候选还是对应规则？",
      "P2 是否暂停到独立语义真值到位？",
    ], M + 7.05, 4.50, 4.80, 1.24, { fontSize: 8.8, spaceAfter: 4 });

    T.card(s, M, 5.98, W - 2 * M, 0.40, { fill: C.INK, line: C.INK });
    s.addText("三句话：短文本 A-B-A 可逆；认证算法正确但真实认证未完成；语义消息读回未成立。", {
      x: M + 0.2, y: 5.98, w: W - 2 * M - 0.4, h: 0.40,
      fontFace: FONT, fontSize: 9.8, color: "D6E2EC", valign: "middle", margin: 0,
    });
    T.takeaway(s, "汇报到此；欢迎针对证据边界、复现协议与下一步优先级提问。");
    T.footer(s, 49);
  }
}

module.exports = { add };
