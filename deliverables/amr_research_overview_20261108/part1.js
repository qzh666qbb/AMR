"use strict";

const T = require("./theme");
const { C, FONT, W, H, M } = T;

function add(pptx) {
  // ---------------- 01 COVER ----------------
  {
    const s = T.blank(pptx, C.INK);
    s.addText("AMR / SWAN 研究汇报 · 2026 年 11 月", {
      x: M, y: 0.72, w: 7.5, h: 0.24,
      fontFace: FONT, fontSize: 9.5, color: C.TEAL, bold: true, charSpacing: 1.5, margin: 0,
    });
    s.addText("句级语义水印的\n划分依赖性", {
      x: M, y: 1.18, w: 7.6, h: 2.1,
      fontFace: FONT, fontSize: 42, bold: true, color: C.WHITE,
      margin: 0, lineSpacingMultiple: 1.18,
    });
    s.addShape("rect", {
      x: M + 0.02, y: 3.48, w: 1.55, h: 0.05,
      fill: { color: C.TEAL }, line: { color: C.TEAL, width: 0 },
    });
    s.addText("条件审计、可逆反例，以及限定范围内的精确最坏分数", {
      x: M, y: 3.78, w: 7.6, h: 0.72,
      fontFace: FONT, fontSize: 16, color: "D6E2EC", margin: 0, lineSpacingMultiple: 1.3,
    });
    s.addText("内部汇报 ｜ 49 页 ｜ 覆盖 2026-08 至 2026-11 的完整证据链", {
      x: M, y: 4.78, w: 7.2, h: 0.28,
      fontFace: FONT, fontSize: 10, color: C.DARK_MUTED, margin: 0,
    });

    // AMR graph motif
    const nodes = [
      { id: "S", x: 8.95, y: 1.85, r: 0.34 },
      { id: "V", x: 10.75, y: 1.55, r: 0.30 },
      { id: "O", x: 11.95, y: 2.72, r: 0.30 },
      { id: "T", x: 11.10, y: 3.95, r: 0.28 },
      { id: "A", x: 9.35, y: 3.55, r: 0.26 },
      { id: "M", x: 9.75, y: 5.05, r: 0.26 },
      { id: "L", x: 11.35, y: 5.35, r: 0.24 },
    ];
    const edges = [["S", "V"], ["V", "O"], ["V", "T"], ["S", "A"], ["A", "M"], ["T", "L"], ["O", "L"]];
    const byId = Object.fromEntries(nodes.map((n) => [n.id, n]));
    edges.forEach(([a, b]) => {
      const na = byId[a], nb = byId[b];
      s.addShape("line", {
        x: na.x, y: na.y, w: nb.x - na.x, h: nb.y - na.y,
        line: { color: "3C6D80", width: 1.4, transparency: 30 },
      });
    });
    nodes.forEach((n) => {
      s.addShape("ellipse", {
        x: n.x - n.r, y: n.y - n.r, w: n.r * 2, h: n.r * 2,
        fill: { color: n.id === "S" ? C.TEAL : C.INK2 },
        line: { color: n.id === "S" ? C.TEAL : "4E7A8C", width: 1.2 },
      });
      s.addText(n.id, {
        x: n.x - n.r, y: n.y - n.r, w: n.r * 2, h: n.r * 2,
        fontFace: FONT, fontSize: n.id === "S" ? 13 : 11, bold: true,
        color: n.id === "S" ? C.INK : "CFE0E8",
        align: "center", valign: "middle", margin: 0,
      });
    });
    s.addText("sentence", { x: 8.55, y: 2.3, w: 1.0, h: 0.2, fontFace: FONT, fontSize: 7.5, color: "6F8FA3", margin: 0 });
    s.addText(":ARG1", { x: 10.05, y: 1.35, w: 0.7, h: 0.18, fontFace: FONT, fontSize: 7.5, color: "6F8FA3", margin: 0 });
    s.addText(":time", { x: 11.35, y: 3.55, w: 0.7, h: 0.18, fontFace: FONT, fontSize: 7.5, color: "6F8FA3", margin: 0 });

    ["系统审计", "精确枚举", "证据边界"].forEach((t, i) => {
      T.chip(s, M + i * 1.55, 6.18, 1.38, t, {
        fill: i === 1 ? C.TEAL : "20394F",
        color: i === 1 ? C.WHITE : "CFE0E8",
        h: 0.36, fontSize: 9.5,
      });
    });
    T.darkFooter(s, 1);
  }

  // ---------------- 02 AGENDA ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "CONTENTS", "汇报结构", "先给结论，再按证据链展开，最后回到可执行判断");
    const parts = [
      ["00", "总览与问题定义", "第 03–10 页", "三条证据流、威胁模型、证据编号"],
      ["01", "从攻击面到句界依赖", "第 11–23 页", "Plan A–P：行为发现、机制诊断、正常长度停止"],
      ["02", "精确重分句认证", "第 24–35 页", "Plan Q–AE：exact DP、官方接口、v17 Go、v18 Stop"],
      ["03", "跨方法与第二篇", "第 36–42 页", "五方法拆合诊断；语义消息写入与读回"],
      ["04", "当前主线与工程体系", "第 43–49 页", "句向量 + AMR 复评、证据工程、投稿裁决"],
    ];
    parts.forEach((p, i) => {
      const y = 1.62 + i * 0.98;
      s.addText(p[0], {
        x: M, y, w: 0.72, h: 0.5,
        fontFace: FONT, fontSize: 20, bold: true, color: C.TEAL, margin: 0,
      });
      s.addText(p[1], {
        x: M + 0.78, y: y - 0.02, w: 3.5, h: 0.36,
        fontFace: FONT, fontSize: 15, bold: true, color: C.INK, margin: 0,
      });
      s.addText(p[2], {
        x: M + 0.78, y: y + 0.32, w: 3.2, h: 0.24,
        fontFace: FONT, fontSize: 9, color: C.MUTED, margin: 0,
      });
      s.addText(p[3], {
        x: 6.55, y: y + 0.03, w: 6.1, h: 0.5,
        fontFace: FONT, fontSize: 10.5, color: C.INK, margin: 0,
      });
      s.addShape("rect", {
        x: M, y: y + 0.82, w: W - 2 * M, h: 0.008,
        fill: { color: C.LINE }, line: { color: C.LINE, width: 0 },
      });
    });
    T.card(s, M, 6.06, W - 2 * M, 0.34, { fill: C.TEAL_L, line: C.TEAL_L });
    s.addText("阅读提示：本汇报把“做过什么”“观察到了什么”“能证明什么”分开陈述；所有 Stop / No-Go 均保留原始含义。", {
      x: M + 0.16, y: 6.06, w: W - 2 * M - 0.3, h: 0.34,
      fontFace: FONT, fontSize: 9.5, color: C.TEAL_D, valign: "middle", margin: 0,
    });
    T.footer(s, 2);
  }

  // ---------------- 03 EXEC SUMMARY ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "EXECUTIVE SUMMARY", "一页看懂：我们做了什么", "一个统一问题，三条证据流，一组明确的能力边界");
    T.stat(s, M, 1.56, 2.92, 1.38, {
      label: "SWAN 短文本 A-B-A 检出", value: "29 → 0 → 29", unit: "/30",
      note: "仅改句末标点，词与词序不变；配对 p=3.73e-9", accent: C.TEAL,
    });
    T.stat(s, M + 3.05, 1.56, 2.92, 1.38, {
      label: "SemStamp 独立原始检测", value: "4.7%", unit: "FPR",
      note: "TPR 95.4%；1,000 校准 + 1,000 独立测试", accent: C.GREEN,
    });
    T.stat(s, M + 6.10, 1.56, 2.92, 1.38, {
      label: "新防御链双 replay 预算", value: "77.62", unit: "GPU-h",
      note: "v3 READINESS_STOP：超 72 h 门 5.62 h", accent: C.BRICK,
    });
    T.stat(s, M + 9.15, 1.56, 2.94, 1.38, {
      label: "P2 完整消息唯一恢复", value: "0", unit: "/12",
      note: "排序有信号，完整解码未建立", accent: C.AMBER,
    });

    const cols = [
      {
        title: "证据流 A｜SWAN 行为审计",
        tag: "有限支持",
        tagColor: C.GREEN, tagFill: C.GREEN_L,
        lines: ["短文本可逆反例成立", "N=1 统计上界足以解释失败", "五方法拆合均出现阈值漂移", "正常长度 count-neutral 未确认"],
      },
      {
        title: "证据流 B｜精确重分句",
        tag: "算法 Go / 认证 Stop",
        tagColor: C.AMBER, tagFill: C.AMBER_L,
        lines: ["两类 DP 与 oracle 完全一致", "穷举对照 44,493 例全部通过", "v17 detector health Go", "v18 容量与预算门 Stop"],
      },
      {
        title: "证据流 C｜语义消息读回",
        tag: "No-Go",
        tagColor: C.BRICK, tagFill: C.BRICK_L,
        lines: ["cycle1 16/24、cycle2 19/24", "W 复述顺序胜率 77.48%", "等频条件下唯一第一 0/12", "完整恢复各 0/12"],
      },
    ];
    cols.forEach((c, i) => {
      const x = M + i * 4.06;
      T.card(s, x, 3.14, 3.86, 2.66, { fill: C.WHITE, line: C.LINE });
      T.chip(s, x + 0.18, 3.30, 1.52, c.tag, { fill: c.tagFill, color: c.tagColor, fontSize: 8.2 });
      s.addText(c.title, {
        x: x + 0.18, y: 3.70, w: 3.5, h: 0.3,
        fontFace: FONT, fontSize: 12.5, bold: true, color: C.INK, margin: 0,
      });
      T.bullets(s, c.lines, x + 0.18, 4.10, 3.48, 1.5, { fontSize: 10.5, spaceAfter: 8 });
    });
    T.takeaway(s, "现在能交付的是一篇“条件审计 + 精确评估”论文；不是“攻破水印”，也不是“已完成认证防御”。");
    T.footer(s, 3);
  }

  // ---------------- 04 UNIFIED QUESTION ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PROBLEM FRAMING", "统一研究问题", "词语与词序不变、只改变分句方式时，检测是否仍然可靠？");
    s.addText("当 $x$ 的词元与顺序固定，仅改变句子边界划分 $P$ 时，检测判定 $D(x,P)$ 如何变化？能否在声明的划分集合上给出最坏值？", {
      x: M, y: 1.56, w: W - 2 * M, h: 0.62,
      fontFace: FONT, fontSize: 14, color: C.INK, margin: 0, lineSpacingMultiple: 1.25,
    });

    const steps = [
      ["写入", "生成侧接受、回退与有效计分次数", "写入是否真的发生？"],
      ["划分", "外部分句器决定检测单元 N", "句界是否可独立改变？"],
      ["表示", "AMR 图 / 句向量随作用域变化", "变化来自 N 还是表示？"],
      ["判定", "模板匹配、聚合与阈值", "漏检与误报是否同时变化？"],
    ];
    steps.forEach((st, i) => {
      const x = M + i * 3.12;
      T.card(s, x, 2.40, 2.82, 1.62, { fill: i === 1 ? C.TEAL_L : C.CARD, line: i === 1 ? C.TEAL_L : C.LINE });
      s.addText(st[0], {
        x: x + 0.18, y: 2.54, w: 1.0, h: 0.28,
        fontFace: FONT, fontSize: 15, bold: true, color: i === 1 ? C.TEAL_D : C.INK, margin: 0,
      });
      s.addText(st[1], {
        x: x + 0.18, y: 2.90, w: 2.48, h: 0.58,
        fontFace: FONT, fontSize: 9.5, color: C.INK, margin: 0, lineSpacingMultiple: 1.15,
      });
      s.addText(st[2], {
        x: x + 0.18, y: 3.55, w: 2.48, h: 0.3,
        fontFace: FONT, fontSize: 8.4, color: C.MUTED, margin: 0,
      });
      if (i < 3) {
        s.addShape("line", {
          x: x + 2.82, y: 3.21, w: 0.30, h: 0,
          line: { color: C.TEAL, width: 1.6, endArrowType: "triangle" },
        });
      }
    });

    const layers = [
      ["行为层", "是否存在可复现的检测变化？", "A-B-A、三臂、跨水印对照", C.TEAL],
      ["机制层", "变化来自单元数、表示还是匹配？", "统计上界、图组合诊断、消融", C.AMBER],
      ["保证层", "声明范围内是否全部可检出？", "exact DP、最坏分数、资源可行性", C.GREEN],
    ];
    layers.forEach((l, i) => {
      const x = M + i * 4.06;
      T.card(s, x, 4.34, 3.86, 1.62, { fill: C.WHITE, line: C.LINE });
      s.addShape("rect", { x, y: 4.34, w: 0.05, h: 1.62, fill: { color: l[3] }, line: { color: l[3], width: 0 } });
      s.addText(l[0], {
        x: x + 0.2, y: 4.48, w: 1.2, h: 0.3,
        fontFace: FONT, fontSize: 13, bold: true, color: l[3], margin: 0,
      });
      s.addText(l[1], {
        x: x + 0.2, y: 4.86, w: 3.45, h: 0.5,
        fontFace: FONT, fontSize: 10.5, color: C.INK, margin: 0,
      });
      s.addText(l[2], {
        x: x + 0.2, y: 5.40, w: 3.45, h: 0.36,
        fontFace: FONT, fontSize: 8.8, color: C.MUTED, margin: 0,
      });
    });
    T.takeaway(s, "三层问题不能互相替代：行为成立不等于机制已识别，算法正确也不等于真实认证已完成。");
    T.footer(s, 4);
  }

  // ---------------- 05 SWAN PIPELINE ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "BACKGROUND I", "SWAN：句级 AMR 模板水印的检测链", "N 由外部分句器决定，而分句器位于水印系统之外");
    const boxes = [
      ["待测文本", "词元 + 标点"],
      ["分句器", "决定检测单元 N"],
      ["AMR parser", "raw R(s)"],
      ["归一化", "候选图 T(R(s))"],
      ["固定 Bank", "S2Match 匹配"],
      ["统计判定", "green 计数 → z"],
    ];
    boxes.forEach((b, i) => {
      const x = M + i * 2.03;
      T.card(s, x, 1.78, 1.78, 1.05, {
        fill: i === 1 ? C.TEAL_L : C.CARD,
        line: i === 1 ? C.TEAL : C.LINE,
      });
      s.addText(b[0], {
        x: x + 0.08, y: 1.90, w: 1.62, h: 0.28,
        fontFace: FONT, fontSize: 11, bold: true, color: i === 1 ? C.TEAL_D : C.INK,
        align: "center", margin: 0,
      });
      s.addText(b[1], {
        x: x + 0.08, y: 2.22, w: 1.62, h: 0.42,
        fontFace: FONT, fontSize: 8.6, color: C.MUTED,
        align: "center", margin: 0,
      });
      if (i < 5) {
        s.addShape("line", {
          x: x + 1.78, y: 2.30, w: 0.25, h: 0,
          line: { color: C.TEAL, width: 1.4, endArrowType: "triangle" },
        });
      }
    });

    T.card(s, M, 3.18, 6.0, 1.66, { fill: C.INK, line: C.INK });
    s.addText("文档统计量", {
      x: M + 0.22, y: 3.32, w: 2.0, h: 0.24,
      fontFace: FONT, fontSize: 9, bold: true, color: C.TEAL, margin: 0,
    });
    s.addText("z = (G − λN) / √(Nλ(1−λ))", {
      x: M + 0.22, y: 3.66, w: 5.6, h: 0.46,
      fontFace: FONT, fontSize: 21, bold: true, color: C.WHITE, margin: 0,
    });
    s.addText("λ = 0.25，阈值 τ = 2.33；G 为命中模板的单元数，N 为检测单元数。", {
      x: M + 0.22, y: 4.22, w: 5.5, h: 0.4,
      fontFace: FONT, fontSize: 9.5, color: "C9D6E2", margin: 0,
    });

    T.card(s, M + 6.25, 3.18, 5.84, 1.66, { fill: C.BRICK_L, line: C.BRICK_L });
    s.addText("关键恒等式", {
      x: M + 6.45, y: 3.32, w: 2.0, h: 0.24,
      fontFace: FONT, fontSize: 9, bold: true, color: C.BRICK, margin: 0,
    });
    s.addText("z_max(N) = √(N(1−λ)/λ) = √(3N)", {
      x: M + 6.45, y: 3.66, w: 5.4, h: 0.44,
      fontFace: FONT, fontSize: 18, bold: true, color: C.BRICK, margin: 0,
    });
    s.addText("N=1 时 z_max=1.732 < 1.807（独立人类阈值）< 2.33。单单元即使命中，也无法越过阈值。", {
      x: M + 6.45, y: 4.18, w: 5.35, h: 0.52,
      fontFace: FONT, fontSize: 9.5, color: C.INK, margin: 0, lineSpacingMultiple: 1.15,
    });

    T.bullets(s, [
      "模板库 B 始终固定；句界改变的是单元数、每个图的文本覆盖范围、匹配分数和参与 z 的 green 数。",
      "因此不能表述为“改变了水印 AMR”或“攻击了 AMR 语义”；应表述为改变输入分割、候选表示和聚合结果。",
      "分句器是系统边界之外的组件，用户对文本的合法编辑即可触达。",
    ], M, 5.10, W - 2 * M, 1.1, { fontSize: 10.6, spaceAfter: 6 });
    T.footer(s, 5);
  }

  // ---------------- 06 SEMSTAMP ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "BACKGROUND II", "SemStamp：句向量 + LSH + 前句状态", "与 SWAN 并列的第二条完整实验链");
    const flow = [
      ["句子", "候选生成"],
      ["句向量", "MPNet 编码"],
      ["LSH 区域", "语义邻域"],
      ["前句签名", "决定接受区"],
      ["计数判定", "命中单元数"],
    ];
    flow.forEach((f, i) => {
      const x = M + i * 2.44;
      T.card(s, x, 1.72, 2.12, 0.92, { fill: i === 4 ? C.GREEN_L : C.CARD, line: i === 4 ? C.GREEN : C.LINE });
      s.addText(f[0], {
        x: x + 0.1, y: 1.84, w: 1.92, h: 0.28,
        fontFace: FONT, fontSize: 11.5, bold: true, color: i === 4 ? C.GREEN : C.INK,
        align: "center", margin: 0,
      });
      s.addText(f[1], {
        x: x + 0.1, y: 2.18, w: 1.92, h: 0.3,
        fontFace: FONT, fontSize: 8.4, color: C.MUTED, align: "center", margin: 0,
      });
      if (i < 4) {
        s.addShape("line", {
          x: x + 2.12, y: 2.18, w: 0.30, h: 0,
          line: { color: C.GREEN, width: 1.4, endArrowType: "triangle" },
        });
      }
    });

    T.card(s, M, 2.92, 6.0, 2.28, { fill: C.WHITE, line: C.LINE });
    s.addText("为什么它能被 exact DP 覆盖", {
      x: M + 0.2, y: 3.06, w: 5.5, h: 0.28,
      fontFace: FONT, fontSize: 12.5, bold: true, color: C.INK, margin: 0,
    });
    T.bullets(s, [
      "SemStamp / k-SemStamp 的分数可写成一阶相邻 unit pair score 之和。",
      "固定 token 身份与顺序后，可用 edge-state DP 精确枚举合法边界。",
      "这与 SWAN 的 whole-graph S2Match 不同：后者不能直接套用该 core。",
    ], M + 0.2, 3.44, 5.55, 1.6, { fontSize: 10.5, spaceAfter: 7 });

    T.card(s, M + 6.25, 2.92, 5.84, 2.28, { fill: C.CARD, line: C.LINE });
    s.addText("百篇诊断：原始检测（校准集经验值）", {
      x: M + 6.45, y: 3.06, w: 5.4, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.INK, margin: 0,
    });
    T.table(s, [
      ["方法", "输入单元", "FPR", "TPR", "AUROC"],
      ["SemStamp", "7.8", "4%", "69%", "0.854"],
      ["SwordStamp", "7.4", "2%", "86%", "0.928"],
      ["SAMark", "10.0", "4%", "62%", "0.884"],
      ["AliMark", "10.0", "4%", "68%", "0.874"],
      ["PMark", "10.0", "4%", "100%", "1.000"],
    ], {
      x: M + 6.42, y: 3.40, w: 5.48,
      colW: [1.45, 1.05, 0.8, 0.9, 1.0],
      fontSize: 8.4, rowH: 0.26,
      align: ["left", "center", "center", "center", "center"],
    });
    T.note(s, "阈值按 5% 目标 FPR 在人类参照上校准；FPR 为同一校准集经验比例，不是独立测试误报。", M + 6.45, 5.02, 5.4, { fontSize: 8 });

    T.takeaway(s, "SemStamp 提供了可精确分解的评分结构，也提供了“生成接受不足会先于攻击发生”的反例。", C.GREEN, C.GREEN_L);
    T.footer(s, 6);
  }

  // ---------------- 07 THREAT MODEL ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "THREAT MODEL", "三种句界操作与评估合同", "只允许改边界，不允许改词、词序和模板库");
    const ops = [
      ["T1 合并", "5 → 1", "把四个句末终止标点替换为分号", "改变 N；主实验操作", C.TEAL],
      ["T2 拆分", "1 → k", "在词序列中插入新的句号", "增加 N；与其他方法对照", C.AMBER],
      ["T3 迁移", "N → N", "移动边界但保持有效计分次数", "隔离 N 效应；正常长度核心端点", C.BRICK],
    ];
    ops.forEach((o, i) => {
      const x = M + i * 4.06;
      T.card(s, x, 1.60, 3.86, 2.12, { fill: C.WHITE, line: C.LINE });
      s.addText(o[0], {
        x: x + 0.2, y: 1.74, w: 2.4, h: 0.3,
        fontFace: FONT, fontSize: 13, bold: true, color: o[4], margin: 0,
      });
      s.addText(o[1], {
        x: x + 2.55, y: 1.68, w: 1.1, h: 0.36,
        fontFace: FONT, fontSize: 18, bold: true, color: o[4], align: "right", margin: 0,
      });
      s.addText(o[2], {
        x: x + 0.2, y: 2.16, w: 3.45, h: 0.58,
        fontFace: FONT, fontSize: 10.2, color: C.INK, margin: 0, lineSpacingMultiple: 1.15,
      });
      s.addText(o[3], {
        x: x + 0.2, y: 2.82, w: 3.45, h: 0.5,
        fontFace: FONT, fontSize: 9, color: C.MUTED, margin: 0,
      });
    });

    T.card(s, M, 3.94, 5.9, 2.34, { fill: C.INK, line: C.INK });
    s.addText("不可违反的约束", {
      x: M + 0.22, y: 4.08, w: 4.0, h: 0.3,
      fontFace: FONT, fontSize: 12, bold: true, color: C.WHITE, margin: 0,
    });
    T.bullets(s, [
      "词元身份与词序不变；不替换同义词、不改变句序。",
      "模板库 B 固定；检测器不读取原始文本、注入位置或原始句界。",
      "无反馈臂在读取检测分数前冻结候选；有反馈臂单独报告。",
      "质量门、完整分母、abstain 和 NaN 处理均在协议中预先冻结。",
    ], M + 0.22, 4.48, 5.4, 1.66, { fontSize: 10, color: "DCE6EF", spaceAfter: 6 });

    T.card(s, M + 6.12, 3.94, 5.98, 2.34, { fill: C.CARD, line: C.LINE });
    s.addText("三类证据合同", {
      x: M + 6.32, y: 4.08, w: 4.0, h: 0.3,
      fontFace: FONT, fontSize: 12, bold: true, color: C.INK, margin: 0,
    });
    T.numbered(s, [
      { t: "行为合同：固定阈值下，检测是否发生可逆变化。", note: "A-B-A、三臂、跨水印对照" },
      { t: "机制合同：变化是否超出 N 的统计上界。", note: "计数守恒、图组合、匹配诊断" },
      { t: "保证合同：声明划分集合上的最低分是否高于阈值。", note: "exact DP + 完整评分管线" },
    ], M + 6.32, 4.46, 5.5, 1.7, { fontSize: 9.8, gap: 0.58 });
    T.footer(s, 7);
  }

  // ---------------- 08 PRIOR WORK ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "RELATED WORK", "别人已经解决了什么，我们还能问什么", "不主张首次提出句界攻击，也不主张通用防御");
    T.table(s, [
      ["工作", "已覆盖的能力", "本文不能重复主张", "仍可追问"],
      ["AliMark", "拆合句失同步、单步重构与比特块对齐", "首次发现拆合风险", "完整恢复搜索与无水印判定"],
      ["SwordStamp", "改写、换序、重分段、语义短段", "首次提出重分段攻击", "实际分段是否属于声明集合"],
      ["PMark", "多通道软证据、分布不失真分析", "任意编辑后的可检出定理", "前缀、步号与完整软计数"],
      ["SAMark", "段落复述、固定单元换序不变", "固定单元换序不变即重分段不变", "单元本身改变时的表示变化"],
      ["SWAN", "句级 AMR 模板证据", "AMR 语义层面的通用攻击", "N 与表示各自的贡献"],
    ], {
      y: 1.58, colW: [1.55, 3.55, 3.55, 3.4], fontSize: 9.3, rowH: 0.52,
      align: ["left", "left", "left", "left"],
    });
    T.card(s, M, 5.02, W - 2 * M, 1.22, { fill: C.TEAL_L, line: C.TEAL_L });
    s.addText("本文的增量", {
      x: M + 0.2, y: 5.14, w: 1.6, h: 0.28,
      fontFace: FONT, fontSize: 10, bold: true, color: C.TEAL_D, margin: 0,
    });
    s.addText("把“句界风险”拆成可复核的三件事：① 条件明确的系统审计；② N 与表示的分层诊断；③ 对两类局部评分检测器的精确最坏值计算。", {
      x: M + 0.2, y: 5.46, w: W - 2 * M - 0.4, h: 0.66,
      fontFace: FONT, fontSize: 11.5, color: C.INK, margin: 0, lineSpacingMultiple: 1.2,
    });
    T.note(s, "文献核验结论：广义 unitization dependence 已被邻近工作覆盖，继续做普通 merge/split 只能复现或补 benchmark。", M, 6.34, W - 2 * M, { fontSize: 8.6 });
    T.footer(s, 8);
  }

  // ---------------- 09 EVIDENCE SYSTEM ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "EVIDENCE SYSTEM", "证据编号与裁决口径", "每条主张只有一个主端点；缺端点自动降级");
    const quads = [
      ["CL", "SWAN 行为与机制", "CL01–CL16", "短文本 A-B-A、正常长度、跨水印", C.TEAL],
      ["CR", "Certified resegmentation", "CR01–CR08", "exact DP、官方接口、detector health", C.GREEN],
      ["EL", "弹性检测工程", "EL01–EL05", "短文本校准、变体存活、v3 P1b", C.AMBER],
      ["SS", "语义序列读回", "SS01–SS04", "写入读回、顺序、AMR vs embedding", C.BRICK],
    ];
    quads.forEach((q, i) => {
      const x = M + (i % 2) * 6.15;
      const y = 1.58 + Math.floor(i / 2) * 1.55;
      T.card(s, x, y, 5.95, 1.36, { fill: C.WHITE, line: C.LINE });
      s.addText(q[0], {
        x: x + 0.18, y: y + 0.14, w: 0.62, h: 0.34,
        fontFace: FONT, fontSize: 18, bold: true, color: q[4], margin: 0,
      });
      s.addText(q[1], {
        x: x + 0.85, y: y + 0.14, w: 3.6, h: 0.28,
        fontFace: FONT, fontSize: 11.5, bold: true, color: C.INK, margin: 0,
      });
      s.addText(q[2], {
        x: x + 0.85, y: y + 0.44, w: 1.5, h: 0.22,
        fontFace: FONT, fontSize: 8.6, color: q[4], margin: 0,
      });
      s.addText(q[3], {
        x: x + 0.18, y: y + 0.80, w: 5.55, h: 0.38,
        fontFace: FONT, fontSize: 9.2, color: C.MUTED, margin: 0,
      });
    });
    const verdicts = [
      ["Go", C.GREEN, C.GREEN_L],
      ["Conditional-Go", C.AMBER, C.AMBER_L],
      ["No-Go", C.BRICK, C.BRICK_L],
      ["Stop", "6B4C7A", "EEE7F2"],
      ["Not Evaluated", C.MUTED, "ECEEF1"],
    ];
    verdicts.forEach((v, i) => {
      T.chip(s, M + i * 2.38, 4.86, 2.12, v[0], { fill: v[2], color: v[1], h: 0.34, fontSize: 9 });
    });
    T.bullets(s, [
      "主端点缺失、哈希变化或确认门未满足时，主张自动降级；历史探索结果不能触发升级。",
      "Stop 只表示当前实现、资产或预算下不可继续，不表示方法在科学上不可能。",
      "模型或助手评审明确标注来源，不写成独立真人真值；事后口径不追认冻结门。",
    ], M, 5.36, W - 2 * M, 0.96, { fontSize: 9.8, spaceAfter: 5 });
    T.footer(s, 9);
  }

  // ---------------- 10 TIMELINE ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "RESEARCH TRAJECTORY", "研究演进：从攻击算子到接口审计", "Plan A–AE，六个阶段，多次主动止损");
    const phases = [
      ["A–D", "08 月", "复现与图算子", "AUROC 0.985；图算子质量与效果权衡", C.MUTED],
      ["E–F", "08–09 月", "反馈搜索与指标纠偏", "93.4% 低分覆盖 → 76.4% Valid ASR", C.TEAL],
      ["G–J", "09 月", "句界收敛与对照", "仅句界 30/30；KGW 0/30", C.TEAL],
      ["K–P", "09–10 月", "防御与正常长度", "防御负结果；两条生成路线 Stop", C.AMBER],
      ["Q–W", "09–10 月", "exact 认证与远端", "算法 Go；v18 预算 Stop", C.BRICK],
      ["X–AE", "10–11 月", "投稿收口与新防御链", "TMLR Conditional-Go；v3 77.62 GPU-h Stop", C.BRICK],
    ];
    s.addShape("rect", {
      x: M, y: 2.55, w: W - 2 * M, h: 0.04,
      fill: { color: C.LINE }, line: { color: C.LINE, width: 0 },
    });
    phases.forEach((p, i) => {
      const x = M + i * 2.04;
      s.addShape("ellipse", {
        x: x + 0.82, y: 2.47, w: 0.20, h: 0.20,
        fill: { color: p[4] }, line: { color: C.WHITE, width: 1.5 },
      });
      s.addText(p[0], {
        x, y: 1.62, w: 1.8, h: 0.34,
        fontFace: FONT, fontSize: 15, bold: true, color: p[4], align: "center", margin: 0,
      });
      s.addText(p[1], {
        x, y: 1.98, w: 1.8, h: 0.22,
        fontFace: FONT, fontSize: 8.4, color: C.MUTED, align: "center", margin: 0,
      });
      s.addText(p[2], {
        x, y: 2.88, w: 1.86, h: 0.5,
        fontFace: FONT, fontSize: 10.2, bold: true, color: C.INK, align: "center", margin: 0,
        lineSpacingMultiple: 1.1,
      });
      s.addText(p[3], {
        x, y: 3.42, w: 1.86, h: 0.78,
        fontFace: FONT, fontSize: 8.4, color: C.MUTED, align: "center", margin: 0,
        lineSpacingMultiple: 1.12,
      });
    });
    T.card(s, M, 4.62, 6.0, 1.56, { fill: C.CARD, line: C.LINE });
    s.addText("转折点 1｜Plan G–H", {
      x: M + 0.2, y: 4.74, w: 4.0, h: 0.26,
      fontFace: FONT, fontSize: 10.5, bold: true, color: C.TEAL, margin: 0,
    });
    s.addText("复杂的联合结构改写不如显式句界操作稳定；随后用严格单变量 A-B-A 把现象收敛为“句界依赖”。", {
      x: M + 0.2, y: 5.04, w: 5.55, h: 0.9,
      fontFace: FONT, fontSize: 10, color: C.INK, margin: 0, lineSpacingMultiple: 1.18,
    });
    T.card(s, M + 6.22, 4.62, 5.88, 1.56, { fill: C.CARD, line: C.LINE });
    s.addText("转折点 2｜Plan Q–AE", {
      x: M + 6.42, y: 4.74, w: 4.0, h: 0.26,
      fontFace: FONT, fontSize: 10.5, bold: true, color: C.BRICK, margin: 0,
    });
    s.addText("广义 unitization 被裁为 No-Go，只保留“固定词序、固定 N、移动预算 k 下的精确最坏值”这一窄切口。", {
      x: M + 6.42, y: 5.04, w: 5.3, h: 0.9,
      fontFace: FONT, fontSize: 10, color: C.INK, margin: 0, lineSpacingMultiple: 1.18,
    });
    T.footer(s, 10);
  }
}

module.exports = { add };
