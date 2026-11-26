"use strict";

const T = require("./theme");
const { C, FONT, W, M } = T;

function add(pptx) {
  // ---------------- 24 SECTION ----------------
  T.section(
    pptx, "02", "精确重分句认证",
    "把问题从“试了几种攻击没失败”推进到“声明范围内所有分句的最低分是多少”。算法正确性、detector health 与真实认证完成度必须分开报告。",
    ["exact DP：独立片段与一阶相邻评分", "官方接口复现与远端工程 v1–v18", "v17 健康门 Go；v18 容量/预算 Stop"],
    24
  );

  // ---------------- 25 FORMALIZATION ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "CERTIFIED RESEGMENTATION", "认证问题：在声明集合上求最坏分数", "不是寻找最强攻击，而是计算所有允许划分的最低检测分数");
    T.card(s, M, 1.56, 7.1, 1.18, { fill: C.INK, line: C.INK });
    s.addText("定义", {
      x: M + 0.22, y: 1.64, w: 1.0, h: 0.2,
      fontFace: FONT, fontSize: 8.2, bold: true, color: C.TEAL, charSpacing: 1.2, margin: 0,
    });
    s.addText("C_k(x)  =  min over  P ∈ A_k(x, P₀)  of  D(x, P)", {
      x: M + 0.22, y: 1.86, w: 6.6, h: 0.34,
      fontFace: FONT, fontSize: 14.6, bold: true, color: C.WHITE, margin: 0,
    });
    s.addText("x：固定 token 序列；P₀：原始边界；A_k：预算 k 内全部合法划分；D：检测分数", {
      x: M + 0.22, y: 2.24, w: 6.6, h: 0.38,
      fontFace: FONT, fontSize: 8.4, color: "C9D6E2", margin: 0, lineSpacingMultiple: 1.12,
    });

    T.card(s, M + 7.25, 1.56, 4.85, 1.18, { fill: C.GREEN_L, line: C.GREEN_L });
    s.addText("若 C_k(x) > τ，且评分管线一致，则集合内全部分句都可检出。", {
      x: M + 7.45, y: 1.56, w: 4.45, h: 1.18,
      fontFace: FONT, fontSize: 11.2, bold: true, color: C.GREEN, valign: "middle", margin: 0,
      lineSpacingMultiple: 1.2,
    });

    const defs = [
      ["固定", "token 身份、顺序与目标单元数", "不允许改词、改序"],
      ["声明", "合法边界集合与移动预算 k", "不覆盖未声明操作"],
      ["精确", "枚举全部合法划分，不采样", "DP 与 brute-force 一致"],
      ["一致", "评分流程与实际检测器相同", "不是近似代理分数"],
    ];
    defs.forEach((d, i) => {
      const x = M + i * 3.12;
      T.card(s, x, 3.02, 2.82, 1.30, { fill: C.CARD, line: C.LINE });
      s.addText(d[0], {
        x: x + 0.18, y: 3.14, w: 0.8, h: 0.3,
        fontFace: FONT, fontSize: 14, bold: true, color: C.TEAL, margin: 0,
      });
      s.addText(d[1], {
        x: x + 0.18, y: 3.50, w: 2.46, h: 0.46,
        fontFace: FONT, fontSize: 9.2, color: C.INK, margin: 0, lineSpacingMultiple: 1.1,
      });
      s.addText(d[2], {
        x: x + 0.18, y: 3.98, w: 2.46, h: 0.22,
        fontFace: FONT, fontSize: 8, color: C.MUTED, margin: 0,
      });
    });

    T.card(s, M, 4.56, 6.0, 1.62, { fill: C.WHITE, line: C.LINE });
    s.addText("这不是什么", {
      x: M + 0.2, y: 4.68, w: 4.0, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.BRICK, margin: 0,
    });
    T.bullets(s, [
      "不是“所有水印方法都认证”；只覆盖两类局部评分。",
      "不是“试过几种攻击没失败”；必须覆盖集合内全部分句。",
      "不是“真实认证成功率”；资源门未过就没有结果。",
    ], M + 0.2, 5.02, 5.45, 1.06, { fontSize: 9.8, spaceAfter: 4 });

    T.card(s, M + 6.22, 4.56, 5.88, 1.62, { fill: C.AMBER_L, line: C.AMBER_L });
    s.addText("认证与原始检测是两件事", {
      x: M + 6.42, y: 4.68, w: 5.0, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.AMBER, margin: 0,
    });
    T.bullets(s, [
      "原始检测健康：v17 FPR 4.7%、TPR 95.4%。",
      "认证完成：需要在该 detector 上跑完 C_k 与证书。",
      "v18 在评分前停止，因此没有任何 certified rate。",
    ], M + 6.42, 5.02, 5.3, 1.06, { fontSize: 9.8, spaceAfter: 4 });
    T.footer(s, 25);
  }

  // ---------------- 26 DP DESIGN ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "EXACT DP", "两类评分，两种精确动态规划", "避免枚举组合爆炸，同时保持与 brute-force 完全一致");
    T.card(s, M, 1.58, 6.0, 2.86, { fill: C.WHITE, line: C.LINE });
    s.addText("独立片段加性评分", {
      x: M + 0.2, y: 1.72, w: 4.0, h: 0.3,
      fontFace: FONT, fontSize: 14, bold: true, color: C.TEAL, margin: 0,
    });
    s.addText("D(x,P) = Σ s(span_i)", {
      x: M + 0.2, y: 2.10, w: 5.4, h: 0.34,
      fontFace: FONT, fontSize: 15, bold: true, color: C.INK, margin: 0,
    });
    T.bullets(s, [
      "状态：已处理到位置 i、已形成 j 个单元。",
      "转移：枚举下一个边界的落点。",
      "适用于 SWAN 类按片段独立匹配的评分。",
    ], M + 0.2, 2.54, 5.4, 1.6, { fontSize: 10.2, spaceAfter: 8 });

    T.card(s, M + 6.22, 1.58, 5.88, 2.86, { fill: C.WHITE, line: C.LINE });
    s.addText("一阶相邻单元对评分", {
      x: M + 6.42, y: 1.72, w: 4.6, h: 0.3,
      fontFace: FONT, fontSize: 14, bold: true, color: C.GREEN, margin: 0,
    });
    s.addText("D(x,P) = Σ q(unit_i, unit_{i+1})", {
      x: M + 6.42, y: 2.10, w: 5.3, h: 0.34,
      fontFace: FONT, fontSize: 14.5, bold: true, color: C.INK, margin: 0,
    });
    T.bullets(s, [
      "状态必须包含“上一个边界”，即 edge-state。",
      "SemStamp / k-SemStamp / SimMark 属于这一类。",
      "不是简单的位置 DP，漏掉前一边界会算错。",
    ], M + 6.42, 2.54, 5.3, 1.6, { fontSize: 10.2, spaceAfter: 8 });

    T.card(s, M, 4.62, W - 2 * M, 1.56, { fill: C.INK, line: C.INK });
    s.addText("Threat set 与实现", {
      x: M + 0.22, y: 4.74, w: 3.0, h: 0.26,
      fontFace: FONT, fontSize: 10, bold: true, color: C.TEAL, margin: 0,
    });
    const items = [
      ["三种操作", "boundary insertion / deletion / relocation"],
      ["预算", "半径 b ≤ 3；固定最终 edge count 分层求解"],
      ["实现", "Python sparse → C++17 grouped / layer-local core"],
      ["原则", "任何资源门失败都自动阻断后继 GPU 任务"],
    ];
    items.forEach((it, i) => {
      const x = M + 0.22 + i * 3.12;
      s.addText(it[0], {
        x, y: 5.06, w: 2.8, h: 0.24,
        fontFace: FONT, fontSize: 10.5, bold: true, color: C.WHITE, margin: 0,
      });
      s.addText(it[1], {
        x, y: 5.36, w: 2.82, h: 0.6,
        fontFace: FONT, fontSize: 8.8, color: "C9D6E2", margin: 0, lineSpacingMultiple: 1.12,
      });
    });
    T.takeaway(s, "精确性是认证的前提：只要 DP 漏掉一个合法划分，C_k 就不再是最坏值。");
    T.footer(s, 26);
  }

  // ---------------- 27 ALGORITHM EVIDENCE ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "ALGORITHM EVIDENCE", "算法正确性：与穷举逐例一致", "零模型、零 GPU 的算法预检");
    T.stat(s, M, 1.58, 2.92, 1.28, { label: "additive 对照合法划分", value: "36,824", note: "5,691 系统 + 2,000 随机实例", accent: C.TEAL });
    T.stat(s, M + 3.05, 1.58, 2.92, 1.28, { label: "300-token / k=3 覆盖", value: "14.6M", note: "14,606,509 个合法划分", accent: C.TEAL });
    T.stat(s, M + 6.10, 1.58, 2.92, 1.28, { label: "pairwise 对照实例", value: "7,669", note: "5,669 系统 + 2,000 随机", accent: C.GREEN });
    T.stat(s, M + 9.15, 1.58, 2.94, 1.28, { label: "合成 null 统计门", value: "80", note: "99,980 篇 synthetic null", accent: C.AMBER });

    T.table(s, [
      ["验证项", "规模", "结果"],
      ["additive DP vs brute force", "36,824 个合法划分", "完全一致"],
      ["pairwise edge-state DP", "7,669 实例 + 1,000 退化对照", "完全一致"],
      ["300-token 最大 pairwise 例", "39,977 个合并状态", "0.8054 s"],
      ["v4 C++ core", "10,000 实例；最大 38,664,070 pair", "零误差；约 18.4 s / 165 MB"],
      ["最大合法划分数", "3.94 × 10¹⁹", "DP 仍可精确求解"],
    ], {
      y: 3.12, colW: [3.3, 4.6, 4.2], fontSize: 9.6, rowH: 0.44,
      align: ["left", "left", "left"],
    });

    T.card(s, M, 5.92, W - 2 * M, 0.38, { fill: C.GREEN_L, line: C.GREEN_L });
    s.addText("这些证据只证明“算法能精确求解且统计流程能 fail-closed”，尚未证明真实 watermarked positive 不会得到空洞证书。", {
      x: M + 0.16, y: 5.92, w: W - 2 * M - 0.3, h: 0.38,
      fontFace: FONT, fontSize: 9.4, color: C.GREEN, valign: "middle", margin: 0,
    });
    T.footer(s, 27);
  }

  // ---------------- 28 OFFICIAL INTERFACES ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "OFFICIAL ADAPTERS", "官方接口复现：适配器正确，不等于资产合格", "SemStamp / SimMark 都是相邻 pair 评分，而不是独立 span 模型");
    T.card(s, M, 1.58, 5.9, 2.10, { fill: C.WHITE, line: C.LINE });
    s.addText("SemStamp", {
      x: M + 0.2, y: 1.70, w: 2.0, h: 0.3,
      fontFace: FONT, fontSize: 15, bold: true, color: C.TEAL, margin: 0,
    });
    T.bullets(s, [
      "60 篇中 43 篇通过 P0 资格。",
      "unit / region / mask / hit / z-score 共 258 个等价门全部一致。",
      "结论：固定接口属于一阶 pairwise 类。",
    ], M + 0.2, 2.06, 5.35, 1.5, { fontSize: 10, spaceAfter: 7 });

    T.card(s, M + 6.22, 1.58, 5.88, 2.10, { fill: C.WHITE, line: C.LINE });
    s.addText("SimMark", {
      x: M + 6.42, y: 1.70, w: 2.0, h: 0.3,
      fontFace: FONT, fontSize: 15, bold: true, color: C.GREEN, margin: 0,
    });
    T.bullets(s, [
      "60/60 篇的预处理、cosine、soft count、z-score 共 240 个门一致。",
      "正式 fit cohort 未授权时，仅用 gamma=0.5 sentinel 验证实现。",
      "sentinel 不等于 detector 健康，也不等于正式参数。",
    ], M + 6.42, 2.06, 5.3, 1.5, { fontSize: 10, spaceAfter: 7 });

    T.card(s, M, 3.94, W - 2 * M, 1.24, { fill: C.BRICK_L, line: C.BRICK_L });
    s.addText("全量 score-blind 资格审计：旧公开资产在 5–35 atom 单位门下流失严重", {
      x: M + 0.2, y: 4.06, w: 10.0, h: 0.26,
      fontFace: FONT, fontSize: 10.8, bold: true, color: C.BRICK, margin: 0,
    });
    const elig = [
      ["SemStamp 三角色", "100 / 119 / 102 篇 eligible"],
      ["SimMark 四角色", "63 / 113 / 96 / 129 篇 eligible"],
      ["结论", "全部低于预注册容量门 → 首个真实 WP2 按合同 Stop"],
    ];
    elig.forEach((e, i) => {
      const x = M + 0.2 + i * 4.05;
      s.addText(e[0], {
        x, y: 4.42, w: 3.8, h: 0.22, fontFace: FONT, fontSize: 8.6, color: C.MUTED, margin: 0,
      });
      s.addText(e[1], {
        x, y: 4.66, w: 3.8, h: 0.3, fontFace: FONT, fontSize: 10.5, bold: true, color: C.INK, margin: 0,
      });
    });

    T.bullets(s, [
      "适配器正确性：官方源码审计 + 真实 provider 等价 + 双重重放。",
      "资产合格性：独立版本化准入；不合格就 Stop，不补样、不缩 threat set。",
      "这两件事不能互相替代；接口等价不保证真实 certificate 非空洞。",
    ], M, 5.42, W - 2 * M, 0.9, { fontSize: 9.8, spaceAfter: 4 });
    T.footer(s, 28);
  }

  // ---------------- 29 V1-V8 ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "REMOTE ENGINEERING v1–v8", "远端工程：每个版本只证伪一个假设", "不放宽旧门，而是逐层排除 adapter、语言、内存与吞吐假设");
    T.table(s, [
      ["版本", "改动", "结果 / 门", "终态"],
      ["v1", "5–35 atom 单位门", "三系统 eligible 全部不足", "Stop"],
      ["v2", "native-512 lossless adapter", "999/1000 positive 有 list 边界无 whitespace", "Stop"],
      ["v3", "virtual structural separator", "Python sparse DP 两次 > 60 s 硬门", "Stop"],
      ["v4", "C++17 grouped / layer-local core", "10,000 实例零误差；最大 18.4 s / 165 MB", "Algorithm-Ready"],
      ["v5", "物化 external pair table", "第 12 篇达到 5,000,001 唯一 pair > 5M 门", "Stop"],
      ["v6", "factorized span-feature core", "外推 22.44 + 71.81 GPU-h > 48 h 门", "Stop"],
      ["v7", "batch 64 / 128 / 256 / 384", "最佳加速 1.0027× < 所需 1.5656×", "Stop"],
      ["v8", "跨文档 token 复用", "复用仅减少 0.6748%；71.38 h；读取范围违规", "Invalid / Stop"],
    ], {
      y: 1.56, colW: [0.85, 4.0, 5.9, 1.35], fontSize: 8.7, rowH: 0.47,
      align: ["center", "left", "left", "center"],
    });
    T.card(s, M, 6.00, W - 2 * M, 0.30, { fill: C.TEAL_L, line: C.TEAL_L });
    s.addText("价值不在“跑了很多版本”，而在于每个失败都定位到一个可复用的工程边界。", {
      x: M + 0.16, y: 6.00, w: W - 2 * M - 0.3, h: 0.30,
      fontFace: FONT, fontSize: 9.6, color: C.TEAL_D, valign: "middle", margin: 0,
    });
    T.footer(s, 29);
  }

  // ---------------- 30 V9-V10 ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "DETECTOR HEALTH FIRST", "v9–v10：攻击前 detector 已经不健康", "先确认检测器健康，再谈 certificate 下降");
    T.card(s, M, 1.58, 6.0, 3.90, { fill: C.WHITE, line: C.LINE });
    s.addText("v9｜SimMark 长跑", {
      x: M + 0.2, y: 1.70, w: 4.0, h: 0.3,
      fontFace: FONT, fontSize: 14, bold: true, color: C.BRICK, margin: 0,
    });
    T.bullets(s, [
      "约 29 h 11 min 完成 200 篇 fit + 1,800 篇 certificate 结构计算。",
      "官方 histogram 得到 gamma = 0.0。",
      "clean-positive baseline 仅 89/1000。",
      "k=1 test FPR 9.25%。",
      "四项主门全部失败。",
    ], M + 0.2, 2.10, 5.45, 2.4, { fontSize: 10.4, spaceAfter: 9 });
    T.card(s, M + 0.2, 4.72, 5.55, 0.54, { fill: C.BRICK_L, line: C.BRICK_L });
    s.addText("检测器本身不健康 → 任何 certificate 下降都不能归因于重分句", {
      x: M + 0.38, y: 4.72, w: 5.2, h: 0.54,
      fontFace: FONT, fontSize: 9.6, bold: true, color: C.BRICK, valign: "middle", margin: 0,
    });

    T.card(s, M + 6.22, 1.58, 5.88, 3.90, { fill: C.WHITE, line: C.LINE });
    s.addText("v10｜SemStamp 健康门优先", {
      x: M + 6.42, y: 1.70, w: 5.2, h: 0.3,
      fontFace: FONT, fontSize: 14, bold: true, color: C.AMBER, margin: 0,
    });
    T.bullets(s, [
      "先跑 P0 health，约 65 s 完成。",
      "clean-positive 974/999，看似健康。",
      "但 test FPR 33/400，单侧 95% 上界 10.88%，超过 8% 门。",
      "Supervisor 按预注册条件早停；certificate 保持 0/1799。",
      "节省约 18.6 GPU-h。",
    ], M + 6.42, 2.10, 5.3, 2.4, { fontSize: 10.4, spaceAfter: 9 });
    T.card(s, M + 6.42, 4.72, 5.5, 0.54, { fill: C.AMBER_L, line: C.AMBER_L });
    s.addText("早停是正确执行，不是实验失败：它避免了把不健康基线当成攻击效果。", {
      x: M + 6.60, y: 4.72, w: 5.15, h: 0.54,
      fontFace: FONT, fontSize: 9.6, bold: true, color: C.AMBER, valign: "middle", margin: 0,
    });
    T.takeaway(s, "大规模计算本身不是研究进展；固定 detector、数据身份和独立 FPR/TPR 先过关，certificate 才有意义。", C.BRICK, C.BRICK_L);
    T.footer(s, 30);
  }

  // ---------------- 31 V11-V16 ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "ASSET REPAIR v11–v16", "资产修复：把“正例身份”重新做成可验证对象", "每一步都保留旧 Stop，不追溯改写");
    const items = [
      ["v11", "定位根因", "official/direct：SimMark 2,000/2,000、SemStamp 1,999/1,999 等价；问题在 Instructor prompt/pooling 与确定性 split。", C.TEAL],
      ["v12", "冻结新身份", "从 C4 validation 审计出 12,612 个合法身份；20 条 smoke 中 2 条退化为 prompt-only 单句，未启动 1,000 条生成。", C.AMBER],
      ["v13", "replacement-aware", "运行到 attempt 372、326 条 eligible 后卡住 84,981 s；确认旧 runner fallback 控制流不可达，Supervisor 停止。", C.BRICK],
      ["v14", "bounded fallback", "attempt 2 产生与 v13 严格前缀不同的 output identity，按复现合同再次 Stop。", C.BRICK],
      ["v15", "causal-prefix", "1,111 次 attempt 自报 1,000 条 positive；H0 发现 5 条 prompt-only 空 continuation 被误计为 positive → H0 Stop。", C.BRICK],
      ["v16", "post-hoc rescue", "机械排除 5 条、保留 995 条，补 5 条合法样本；995+5=1000，身份零重叠 → H0 Go。", C.GREEN],
    ];
    items.forEach((it, i) => {
      const col = i % 3;
      const row = Math.floor(i / 3);
      const x = M + col * 4.06;
      const y = 1.58 + row * 2.28;
      T.card(s, x, y, 3.86, 2.08, { fill: C.WHITE, line: C.LINE });
      s.addText(it[0], {
        x: x + 0.18, y: y + 0.12, w: 0.62, h: 0.28,
        fontFace: FONT, fontSize: 13, bold: true, color: it[3], margin: 0,
      });
      s.addText(it[1], {
        x: x + 0.82, y: y + 0.12, w: 2.8, h: 0.28,
        fontFace: FONT, fontSize: 10.5, bold: true, color: C.INK, margin: 0,
      });
      s.addText(it[2], {
        x: x + 0.18, y: y + 0.50, w: 3.5, h: 1.42,
        fontFace: FONT, fontSize: 8.9, color: C.MUTED, margin: 0, lineSpacingMultiple: 1.18,
      });
    });
    T.takeaway(s, "v16 的 Go 只说明资产身份和验证规则闭合；它不提供 detector 或 certificate 结果，也不把 v15 改写为成功。", C.GREEN, C.GREEN_L);
    T.footer(s, 31);
  }

  // ---------------- 32 V17 B0 ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "v17 ｜ B0 DETECTOR HEALTH", "最终 SemStamp detector health：B0 Go", "这是后续认证的前提，不是认证本身");
    T.stat(s, M, 1.58, 2.92, 1.40, { label: "校准阈值（951st order stat）", value: "1.6667", note: "1,000 calibration null", accent: C.TEAL });
    T.stat(s, M + 3.05, 1.58, 2.92, 1.40, { label: "独立 test FPR", value: "4.7", unit: "%", note: "47/1000；CP95 上界 5.95%", accent: C.GREEN });
    T.stat(s, M + 6.10, 1.58, 2.92, 1.40, { label: "positive TPR", value: "95.4", unit: "%", note: "954/1000；CP95 下界 94.16%", accent: C.GREEN });
    T.stat(s, M + 9.15, 1.58, 2.94, 1.40, { label: "两次 3,000 行 replay", value: "0", unit: "误差", note: "official/direct 6,000 项一致", accent: C.TEAL });

    T.card(s, M, 3.22, 6.0, 2.86, { fill: C.WHITE, line: C.LINE });
    s.addText("运行与资源", {
      x: M + 0.2, y: 3.34, w: 4.0, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.INK, margin: 0,
    });
    T.table(s, [
      ["项目", "数值"],
      ["GPU", "RTX 3090"],
      ["评分调用", "6,000 次"],
      ["耗时", "476.90 s"],
      ["峰值显存", "12.06%"],
      ["replay", "两次逐字一致"],
    ], {
      x: M + 0.2, y: 3.68, w: 5.5, colW: [2.0, 3.5], fontSize: 9, rowH: 0.30,
      align: ["left", "left"],
    });

    T.card(s, M + 6.22, 3.22, 5.88, 2.86, { fill: C.GREEN_L, line: C.GREEN_L });
    s.addText("B0 Go 的准确含义", {
      x: M + 6.42, y: 3.34, w: 5.0, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.GREEN, margin: 0,
    });
    T.bullets(s, [
      "固定 detector 与数据身份成立。",
      "独立 FPR 与 TPR 都在可接受范围。",
      "只授权另立 B1 exact-certificate 协议。",
      "不授权直接把 B0 数字写成 certified rate。",
    ], M + 6.42, 3.70, 5.3, 1.9, { fontSize: 10.2, spaceAfter: 8 });
    T.takeaway(s, "这是全项目唯一一个“真实 detector health”通过的门；它的价值是让后续 Stop 可以被正确解释。", C.GREEN, C.GREEN_L);
    T.footer(s, 32);
  }

  // ---------------- 33 V18 B1 ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "v18 ｜ B1 EXACT CERTIFICATE", "v18：在 certificate scoring 前被容量与预算门停住", "score-blind readiness 通过，但 workload 本身超限");
    const gates = [
      ["单篇 pruned pair", "78,642,945", "> 50,000,000", C.BRICK],
      ["单篇 all-allowed pair", "83,540,900", "> 50,000,000", C.BRICK],
      ["双 replay 预算", "86.6501 GPU-h", "> 72 h", C.BRICK],
    ];
    gates.forEach((g, i) => {
      const x = M + i * 4.06;
      T.card(s, x, 1.58, 3.86, 1.62, { fill: C.BRICK_L, line: C.BRICK_L });
      s.addText(g[0], {
        x: x + 0.18, y: 1.70, w: 3.5, h: 0.24,
        fontFace: FONT, fontSize: 8.8, color: C.MUTED, margin: 0,
      });
      s.addText(g[1], {
        x: x + 0.18, y: 1.98, w: 3.5, h: 0.42,
        fontFace: FONT, fontSize: 19, bold: true, color: C.BRICK, margin: 0,
      });
      s.addText(g[2], {
        x: x + 0.18, y: 2.44, w: 3.5, h: 0.26,
        fontFace: FONT, fontSize: 9, color: C.BRICK, margin: 0,
      });
    });

    T.card(s, M, 3.44, 6.0, 2.66, { fill: C.INK, line: C.INK });
    s.addText("自动 gate 的终态", {
      x: M + 0.22, y: 3.56, w: 4.0, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.WHITE, margin: 0,
    });
    s.addText("STOPPED / Not started", {
      x: M + 0.22, y: 3.94, w: 5.5, h: 0.5,
      fontFace: FONT, fontSize: 24, bold: true, color: C.BRICK, margin: 0,
    });
    T.bullets(s, [
      "3,000/3,000 篇完成 score-blind workload / readiness。",
      "detector、region、score、threshold、certificate 调用全部为 0。",
      "独立 auditor 复算容量、预算、身份与 heartbeat：pass / stop。",
    ], M + 0.22, 4.56, 5.45, 1.4, { fontSize: 9.8, color: "D6E2EC", spaceAfter: 5 });

    T.card(s, M + 6.22, 3.44, 5.88, 2.66, { fill: C.WHITE, line: C.LINE });
    s.addText("它证明了什么、没证明什么", {
      x: M + 6.42, y: 3.56, w: 5.2, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.INK, margin: 0,
    });
    T.bullets(s, [
      "证明：当前 exact 实现 + RTX 3090 预算无法覆盖该 threat set。",
      "不证明：SemStamp 在重分句下不鲁棒。",
      "不产生：threshold、FPR、TPR、witness 或 certified-rate 结果。",
      "不授权：v19、exact successor、cheap-bound successor 或 paid run。",
    ], M + 6.42, 3.94, 5.3, 2.0, { fontSize: 9.9, spaceAfter: 7 });
    T.takeaway(s, "这是资源 Stop，不是科学 No-Go；两者在文档和汇报里必须分开。", C.BRICK, C.BRICK_L);
    T.footer(s, 33);
  }

  // ---------------- 34 DEFENSE V1-V3 ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "CERTIFIED DEFENSE v1–v3", "新防御链：三次 Stop，逐步把问题逼到预算边界", "每次另立版本，不抬高旧门、不删除超限样本");
    T.table(s, [
      ["版本", "关键改动", "验证结果", "终态"],
      ["v1", "Unicode \\S+ maximal span atom", "renderer 2,958/3,000 严格恢复；42 条 NLTK 边界落在 atom 内（17/20/5）", "WP3_HEALTH_STOP"],
      ["v2", "refined atom：允许句界成为 atom 边界", "3,000/3,000 exact render；59 zero-byte gap；6,000/6,000 评分一致；FPR 4.7% / TPR 95.4%", "WP4_CORE_CAP_STOP"],
      ["v3", "完整 compiled variable-N core", "46,501 target solve；200M pair 门通过；双 replay 77.6152 GPU-h > 72 h（7.80%）", "READINESS_STOP"],
    ], {
      y: 1.56, colW: [0.85, 3.30, 6.20, 1.74], fontSize: 8.6, rowH: 0.84,
      align: ["center", "left", "left", "center"],
    });
    T.card(s, M, 5.02, 6.0, 1.18, { fill: C.WHITE, line: C.LINE });
    s.addText("v1：载体合同不成立", {
      x: M + 0.2, y: 5.12, w: 5.3, h: 0.26,
      fontFace: FONT, fontSize: 10.5, bold: true, color: C.BRICK, margin: 0,
    });
    s.addText("42 条失败证明的是 renderer 无法逐字节恢复 detector units，不是 DP 错误，也不是 detector 性能失败。", {
      x: M + 0.2, y: 5.42, w: 5.45, h: 0.68,
      fontFace: FONT, fontSize: 9.4, color: C.INK, margin: 0, lineSpacingMultiple: 1.15,
    });
    T.card(s, M + 6.22, 5.02, 5.88, 1.18, { fill: C.WHITE, line: C.LINE });
    s.addText("v2–v3：从算法到预算", {
      x: M + 6.42, y: 5.12, w: 5.3, h: 0.26,
      fontFace: FONT, fontSize: 10.5, bold: true, color: C.AMBER, margin: 0,
    });
    s.addText("v2 已证明 refined renderer 没有改变健康 detector；v3 证明完整 threat set 在冻结实现与 3090 上仍超 72 h。", {
      x: M + 6.42, y: 5.42, w: 5.3, h: 0.68,
      fontFace: FONT, fontSize: 9.4, color: C.INK, margin: 0, lineSpacingMultiple: 1.15,
    });
    T.takeaway(s, "三次 Stop 分别对应：载体合同、核心容量、完整预算；没有一次被包装成“防御效果不足”。");
    T.footer(s, 34);
  }

  // ---------------- 35 CERT CONCLUSION ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "CERTIFICATION ｜ BOTTOM LINE", "认证线结论：Go 的是算法，不是认证", "把“能算”“检测器健康”“真实认证完成”分成三件事");
    const rows = [
      ["算法正确", "additive / pairwise DP 与 oracle 一致", "Go", C.GREEN],
      ["统计流程", "99,980 合成 null、80 个 FPR 门", "合成范围 Go", C.GREEN],
      ["官方接口", "SemStamp/SimMark 真实 provider 等价", "Go", C.GREEN],
      ["Detector health", "v17：FPR 4.7%、TPR 95.4%", "Go", C.GREEN],
      ["真实 certificate", "v18 在评分前 Stop", "未执行", C.BRICK],
      ["防御效果", "未进入 baseline / robust encoder", "未执行", C.BRICK],
    ];
    rows.forEach((r, i) => {
      const y = 1.58 + i * 0.66;
      T.card(s, M, y, W - 2 * M, 0.54, { fill: i % 2 === 0 ? C.CARD : C.WHITE, line: C.LINE });
      s.addText(r[0], {
        x: M + 0.2, y, w: 2.4, h: 0.54,
        fontFace: FONT, fontSize: 10.5, bold: true, color: C.INK, valign: "middle", margin: 0,
      });
      s.addText(r[1], {
        x: M + 2.7, y, w: 7.4, h: 0.54,
        fontFace: FONT, fontSize: 9.4, color: C.MUTED, valign: "middle", margin: 0,
      });
      T.chip(s, M + 10.35, y + 0.11, 1.75, r[2], {
        fill: r[3] === C.GREEN ? C.GREEN_L : C.BRICK_L,
        color: r[3], h: 0.32, fontSize: 8.6,
      });
    });
    T.card(s, M, 5.64, W - 2 * M, 0.62, { fill: C.INK, line: C.INK });
    s.addText("Scope：固定 token 身份/顺序、声明的合法边界与迁移预算、指定 fragment scoring；不覆盖全部五方法，也不等于通用鲁棒性。", {
      x: M + 0.2, y: 5.64, w: W - 2 * M - 0.4, h: 0.62,
      fontFace: FONT, fontSize: 9.8, color: "D6E2EC", valign: "middle", margin: 0,
    });
    T.footer(s, 35);
  }
}

module.exports = { add };
