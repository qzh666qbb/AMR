"use strict";

const T = require("./theme");
const { C, FONT, W, M } = T;

function add(pptx) {
  // ---------------- 11 SECTION ----------------
  T.section(
    pptx, "01", "从攻击面到句界依赖",
    "先用真实系统找出可复现的检测变化，再把“复杂结构改写”收敛为“句界”这个单一变量；最后用正常长度与质量门检验结论能否外推。",
    ["Plan A–F：复现、图算子、反馈搜索与指标纠偏", "Plan G–J：三臂确认、严格 A-B-A、跨水印对照", "Plan K–P：防御负结果与两条正常长度路线的停止"],
    11
  );

  // ---------------- 12 PLAN A ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PLAN A ｜ REPRODUCTION", "起点：SWAN 在原始条件下确实很强", "250 段 RealNews 资产上的本地管线复现");
    T.stat(s, M, 1.58, 2.92, 1.32, { label: "AUROC", value: "0.985", note: "本地 SWAN 管线，250 段 RealNews", accent: C.TEAL });
    T.stat(s, M + 3.05, 1.58, 2.92, 1.32, { label: "TPR @ 1% FPR", value: "89.2", unit: "%", note: "原始检测工作点", accent: C.TEAL });
    T.stat(s, M + 6.10, 1.58, 2.92, 1.32, { label: "TPR @ 5% FPR", value: "94.4", unit: "%", note: "原始检测工作点", accent: C.TEAL });
    T.stat(s, M + 9.15, 1.58, 2.94, 1.32, { label: "普通复述历史有效率", value: "6.7", unit: "%", note: "与句界操作形成鲜明对比", accent: C.BRICK });

    T.card(s, M, 3.14, 6.0, 2.42, { fill: C.WHITE, line: C.LINE });
    s.addText("三类早期尝试的历史有效成功率", {
      x: M + 0.2, y: 3.28, w: 5.4, h: 0.28,
      fontFace: FONT, fontSize: 12, bold: true, color: C.INK, margin: 0,
    });
    const rows = [
      ["普通复述", "6.7%", 0.18],
      ["句界变换", "30.9%", 0.78],
      ["AMR 引导改写", "21.1%", 0.53],
    ];
    rows.forEach((r, i) => {
      const y = 3.76 + i * 0.52;
      s.addText(r[0], { x: M + 0.2, y, w: 1.8, h: 0.24, fontFace: FONT, fontSize: 10, color: C.INK, margin: 0 });
      s.addShape("roundRect", {
        x: M + 2.0, y: y + 0.02, w: r[2] * 2.4, h: 0.20,
        fill: { color: i === 1 ? C.TEAL : C.MUTED }, line: { color: i === 1 ? C.TEAL : C.MUTED, width: 0 }, rectRadius: 0.04,
      });
      s.addText(r[1], { x: M + 4.55, y, w: 0.8, h: 0.24, fontFace: FONT, fontSize: 10, bold: true, color: C.INK, margin: 0 });
    });

    T.card(s, M + 6.22, 3.14, 5.88, 2.42, { fill: C.CARD, line: C.LINE });
    s.addText("必须保留的限定", {
      x: M + 6.42, y: 3.28, w: 4.0, h: 0.28,
      fontFace: FONT, fontSize: 12, bold: true, color: C.BRICK, margin: 0,
    });
    T.bullets(s, [
      "这是当时配置下的本地复现，不称为论文生成模型的完整等价复现。",
      "三组成功率来自不同探索分母与质量口径，不能直接横向比较。",
      "它们只用于说明攻击面存在，不建立任何一般性能上限。",
    ], M + 6.42, 3.66, 5.3, 1.7, { fontSize: 10, spaceAfter: 8 });
    T.takeaway(s, "基线越强，后面的“复杂图算子失败”越说明问题不在检测器整体，而在接口与候选选择。");
    T.footer(s, 12);
  }

  // ---------------- 13 PLAN B-D ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PLAN B–D ｜ AMR OPERATORS", "三次图算子尝试：效果与语义保真此消彼长", "直接修改 AMR 图结构，再回译、重解析、送检");
    const cols = [
      {
        tag: "Plan B", title: "浅层图变换",
        items: ["节点概念同义替换", "语义边角色反向", "序列化顺序重排（负对照）", "modifier 子图重挂载"],
        metrics: [["平均 z", "3.148"], ["低于 2.33", "20.0%"], ["AUROC", "0.982"]],
        note: "浅层修改常被 parser 规范化抹平。",
      },
      {
        tag: "Plan C", title: "受限强算子",
        items: ["modifier 子图交换", "类型约束论元调整", "共指子图重绑定", "谓词框架同步改写"],
        metrics: [["低分率", "约 23%"], ["AUROC", "0.974"], ["质量通过", "46%"]],
        note: "算子越强，越容易篡改核心角色。",
      },
      {
        tag: "Plan D", title: "重入拓扑",
        items: ["共享节点拆分", "同类型节点合并", "重绑定与论元重排", "每段至少 16 个候选"],
        metrics: [["低分率", "26.7%"], ["质量通过", "约 50%"], ["样本", "30 段"]],
        note: "局部算子收益有限，不能外推为不可能。",
      },
    ];
    cols.forEach((c, i) => {
      const x = M + i * 4.06;
      T.card(s, x, 1.58, 3.86, 4.06, { fill: C.WHITE, line: C.LINE });
      T.chip(s, x + 0.18, 1.72, 0.92, c.tag, { fill: C.TEAL_L, color: C.TEAL_D, fontSize: 8.2 });
      s.addText(c.title, {
        x: x + 1.18, y: 1.72, w: 2.5, h: 0.3,
        fontFace: FONT, fontSize: 13, bold: true, color: C.INK, margin: 0,
      });
      T.bullets(s, c.items, x + 0.18, 2.18, 3.46, 1.5, { fontSize: 9.8, spaceAfter: 6 });
      c.metrics.forEach((m, j) => {
        const y = 3.70 + j * 0.46;
        s.addText(m[0], {
          x: x + 0.18, y, w: 1.9, h: 0.24, fontFace: FONT, fontSize: 9.2, color: C.MUTED, margin: 0,
        });
        s.addText(m[1], {
          x: x + 2.1, y: y - 0.02, w: 1.55, h: 0.28, fontFace: FONT, fontSize: 12, bold: true,
          color: i === 2 ? C.BRICK : C.TEAL, align: "right", margin: 0,
        });
      });
      s.addShape("rect", { x: x + 0.18, y: 5.14, w: 3.5, h: 0.008, fill: { color: C.LINE }, line: { color: C.LINE, width: 0 } });
      s.addText(c.note, {
        x: x + 0.18, y: 5.24, w: 3.45, h: 0.3,
        fontFace: FONT, fontSize: 8.8, color: C.MUTED, margin: 0,
      });
    });
    T.takeaway(s, "图算子路线暴露了根本矛盾：能显著降分的修改往往破坏事实；保住语义的修改又常被规范化吸收。", C.BRICK, C.BRICK_L);
    T.footer(s, 13);
  }

  // ---------------- 14 PLAN E-F ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PLAN E–F ｜ FEEDBACK & METRIC", "从“最低分候选覆盖”到“质量约束下的有效攻击”", "反馈搜索很强，但原始指标把覆盖当成了成功率");
    T.stat(s, M, 1.58, 2.92, 1.30, { label: "250 段 × 4 候选低分率", value: "93.4", unit: "%", note: "原始低分候选占比", accent: C.TEAL });
    T.stat(s, M + 3.05, 1.58, 2.92, 1.30, { label: "每段至少一个低分候选", value: "249", unit: "/250", note: "这是覆盖率，不是有效攻击率", accent: C.AMBER });
    T.stat(s, M + 6.10, 1.58, 2.92, 1.30, { label: "质量约束 Valid ASR", value: "76.4", unit: "%", note: "191/250，固定预算", accent: C.GREEN });
    T.stat(s, M + 9.15, 1.58, 2.94, 1.30, { label: "加入自适应补救", value: "87.2", unit: "%", note: "218/250，累计成功", accent: C.GREEN });

    T.card(s, M, 3.16, W - 2 * M, 1.20, { fill: C.CARD, line: C.LINE });
    const flow = [
      ["1000 个候选", "每段固定 4 个"],
      ["低分候选", "93.4% 低于阈值"],
      ["质量门", "语义与可读性"],
      ["Valid Attack", "191/250 → 218/250"],
    ];
    flow.forEach((f, i) => {
      const x = M + 0.3 + i * 3.12;
      s.addText(f[0], {
        x, y: 3.36, w: 2.5, h: 0.3, fontFace: FONT, fontSize: 13, bold: true,
        color: i === 3 ? C.GREEN : C.INK, align: "center", margin: 0,
      });
      s.addText(f[1], {
        x, y: 3.70, w: 2.5, h: 0.26, fontFace: FONT, fontSize: 9, color: C.MUTED, align: "center", margin: 0,
      });
      if (i < 3) {
        s.addShape("line", {
          x: x + 2.55, y: 3.54, w: 0.5, h: 0,
          line: { color: C.TEAL, width: 1.6, endArrowType: "triangle" },
        });
      }
    });

    T.card(s, M, 4.62, 5.95, 1.52, { fill: C.WHITE, line: C.LINE });
    s.addText("Plan E：反馈驱动的候选搜索", {
      x: M + 0.2, y: 4.74, w: 5.3, h: 0.26,
      fontFace: FONT, fontSize: 10.5, bold: true, color: C.TEAL, margin: 0,
    });
    T.bullets(s, [
      "候选 AUROC 0.728；TPR@1% FPR 仅 6.6%。",
      "249/250 只表示“至少存在一个低分候选”，包含质量失败。",
    ], M + 0.2, 5.06, 5.45, 0.98, { fontSize: 9.6, spaceAfter: 5 });

    T.card(s, M + 6.12, 4.62, 5.98, 1.52, { fill: C.WHITE, line: C.LINE });
    s.addText("Plan F：指标口径纠偏", {
      x: M + 6.32, y: 4.74, w: 5.3, h: 0.26,
      fontFace: FONT, fontSize: 10.5, bold: true, color: C.GREEN, margin: 0,
    });
    T.bullets(s, [
      "先过质量门，再判断是否逃逸；失败样本保留在分母。",
      "固定预算 76.4%，自适应补救 87.2%，两者分开报告。",
    ], M + 6.32, 5.06, 5.4, 0.98, { fontSize: 9.6, spaceAfter: 5 });
    T.takeaway(s, "指标纠偏不是文字游戏：它把“检测器分数大面积下降”与“质量合格的有效攻击”彻底分开。", C.GREEN, C.GREEN_L);
    T.footer(s, 14);
  }

  // ---------------- 15 PLAN G ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PLAN G ｜ THREE-ARM CONFIRMATION", "独立三臂确认：显式句界操作压倒复杂改写", "30 个全新且不重叠的 C4 提示，每段固定 4 候选");
    T.table(s, [
      ["攻击组", "有反馈 Valid ASR", "无反馈 Valid ASR", "结论"],
      ["普通同义改写", "2/30 ｜ 6.7%", "2/30 ｜ 6.7%", "弱"],
      ["完整 Plan E", "16/30 ｜ 53.3%", "10/30 ｜ 33.3%", "中等，依赖反馈"],
      ["仅句界重组", "30/30 ｜ 100%", "29/30 ｜ 96.7%", "最强且几乎不依赖反馈"],
    ], {
      y: 1.62, colW: [3.2, 3.05, 3.05, 2.8], fontSize: 10.5, rowH: 0.52,
      align: ["left", "center", "center", "left"],
    });
    T.card(s, M, 3.52, 5.9, 2.62, { fill: C.TEAL_L, line: C.TEAL_L });
    s.addText("这组结果推翻了什么", {
      x: M + 0.2, y: 3.66, w: 5.2, h: 0.28,
      fontFace: FONT, fontSize: 12, bold: true, color: C.TEAL_D, margin: 0,
    });
    T.bullets(s, [
      "“越复杂的联合结构改写越强”不成立；复杂改写反而更不稳定。",
      "高成功率不依赖检测器反馈：无反馈仍有 96.7%。",
      "方法排序从“堆算子”转向“找准接口变量”。",
    ], M + 0.2, 4.02, 5.4, 1.8, { fontSize: 10.4, spaceAfter: 8 });

    T.card(s, M + 6.12, 3.52, 5.98, 2.62, { fill: C.WHITE, line: C.LINE });
    s.addText("不能过度解释的地方", {
      x: M + 6.32, y: 3.66, w: 4.5, h: 0.28,
      fontFace: FONT, fontSize: 12, bold: true, color: C.BRICK, margin: 0,
    });
    T.bullets(s, [
      "“仅句界重组”是生成指令分组，候选文本仍可能伴随词汇变化。",
      "因此这完成的是方法排序与诱因收敛，不是严格单变量因果实验。",
      "真正的单变量证据要等 Plan H 的确定性标点替换。",
    ], M + 6.32, 4.02, 5.4, 1.8, { fontSize: 10.4, spaceAfter: 8 });
    T.takeaway(s, "这一步把研究主线从“寻找最强攻击算子”收敛到“审计句界这个接口变量”。");
    T.footer(s, 15);
  }

  // ---------------- 16 PLAN H ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PLAN H ｜ STRICT A-B-A", "严格 A-B-A：只改四个句末标点", "30 篇五句短文本，17–46 词，平均 30.9 词");
    const stages = [
      ["A", "原始文本", "5 个检测单元", "29/30 检出", C.GREEN],
      ["B", "仅替换标点", "合并为 1 个单元", "0/30 检出", C.BRICK],
      ["A′", "精确恢复边界", "回到 5 个单元", "29/30 检出", C.GREEN],
    ];
    stages.forEach((st, i) => {
      const x = M + i * 4.06;
      T.card(s, x, 1.60, 3.86, 2.28, {
        fill: i === 1 ? C.BRICK_L : C.GREEN_L,
        line: i === 1 ? C.BRICK_L : C.GREEN_L,
      });
      s.addText(st[0], {
        x: x + 0.18, y: 1.72, w: 0.7, h: 0.4,
        fontFace: FONT, fontSize: 22, bold: true, color: st[4], margin: 0,
      });
      s.addText(st[1], {
        x: x + 0.9, y: 1.76, w: 2.7, h: 0.3,
        fontFace: FONT, fontSize: 13, bold: true, color: C.INK, margin: 0,
      });
      s.addText(st[2], {
        x: x + 0.18, y: 2.24, w: 3.4, h: 0.26,
        fontFace: FONT, fontSize: 9.5, color: C.MUTED, margin: 0,
      });
      s.addText(st[3], {
        x: x + 0.18, y: 2.66, w: 3.4, h: 0.62,
        fontFace: FONT, fontSize: 24, bold: true, color: st[4], margin: 0,
      });
      if (i < 2) {
        s.addShape("line", {
          x: x + 3.88, y: 2.74, w: 0.16, h: 0,
          line: { color: C.TEAL, width: 1.8, endArrowType: "triangle" },
        });
      }
    });

    T.card(s, M, 4.16, 6.0, 2.02, { fill: C.WHITE, line: C.LINE });
    s.addText("统计与复现", {
      x: M + 0.2, y: 4.28, w: 3.0, h: 0.26,
      fontFace: FONT, fontSize: 11, bold: true, color: C.INK, margin: 0,
    });
    T.bullets(s, [
      "配对 McNemar 精确双侧检验 p = 3.73 × 10⁻⁹。",
      "五句全部通过注入门的 21 篇：21/21 → 21/21 → 21/21。",
      "换成独立人类校准阈值 1.807 后，仍是 29 → 0 → 29。",
    ], M + 0.2, 4.62, 5.5, 1.44, { fontSize: 10.2, spaceAfter: 7 });

    T.card(s, M + 6.22, 4.16, 5.88, 2.02, { fill: C.BRICK_L, line: C.BRICK_L });
    s.addText("边界：它证明了什么", {
      x: M + 6.42, y: 4.28, w: 5.0, h: 0.26,
      fontFace: FONT, fontSize: 11, bold: true, color: C.BRICK, margin: 0,
    });
    T.bullets(s, [
      "证明句界本身足以成为端到端检测决策的触发变量。",
      "不证明两个标点版本在语言学层面完全语义等价。",
      "不证明“AMR 语义被攻击”；命中数下降与 N 下降同时发生。",
    ], M + 6.42, 4.62, 5.35, 1.44, { fontSize: 10.2, spaceAfter: 7 });
    T.takeaway(s, "这是全项目最硬的行为证据：可逆、配对、词与词序不变、两个独立阈值都复现。", C.GREEN, C.GREEN_L);
    T.footer(s, 16);
  }

  // ---------------- 17 PLAN I ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PLAN I ｜ STATISTICAL SEPARATION", "为什么合并成 1 个单元必然失败", "单单元上限已经低于阈值，不需要额外假设");
    T.card(s, M, 1.58, 6.0, 1.60, { fill: C.INK, line: C.INK });
    s.addText("z = (G − λN) / √(Nλ(1−λ))", {
      x: M + 0.22, y: 1.76, w: 5.5, h: 0.42,
      fontFace: FONT, fontSize: 20, bold: true, color: C.WHITE, margin: 0,
    });
    s.addText("z_max(N) = √(N(1−λ)/λ) = √(3N)，λ = 0.25", {
      x: M + 0.22, y: 2.26, w: 5.5, h: 0.32,
      fontFace: FONT, fontSize: 12.5, color: C.TEAL, margin: 0,
    });
    s.addText("N=1：z_max = 1.732 < 1.807（人类阈值）< 2.33（默认阈值）", {
      x: M + 0.22, y: 2.62, w: 5.55, h: 0.34,
      fontFace: FONT, fontSize: 10, color: "D6E2EC", margin: 0,
    });

    T.card(s, M + 6.22, 1.58, 5.88, 2.38, { fill: C.CARD, line: C.LINE });
    s.addText("N 与 z_max 的关系", {
      x: M + 6.42, y: 1.70, w: 4.0, h: 0.24,
      fontFace: FONT, fontSize: 9.5, bold: true, color: C.INK, margin: 0,
    });
    const vals = [1.732, 2.449, 3.0, 3.464, 3.873];
    vals.forEach((v, i) => {
      const y = 2.04 + i * 0.34;
      s.addText(`N=${i + 1}`, {
        x: M + 6.42, y, w: 0.5, h: 0.22, fontFace: FONT, fontSize: 8.5, color: C.MUTED, margin: 0,
      });
      s.addShape("roundRect", {
        x: M + 6.98, y: y + 0.03, w: v * 0.78, h: 0.16,
        fill: { color: i === 0 ? C.BRICK : C.TEAL }, line: { color: i === 0 ? C.BRICK : C.TEAL, width: 0 }, rectRadius: 0.03,
      });
      s.addText(v.toFixed(3), {
        x: M + 6.98 + v * 0.78 + 0.06, y, w: 0.6, h: 0.22, fontFace: FONT, fontSize: 8, color: C.INK, margin: 0,
      });
    });
    s.addText("τ = 2.33", {
      x: M + 6.98 + 2.33 * 0.78 - 0.18, y: 3.72, w: 0.6, h: 0.2,
      fontFace: FONT, fontSize: 7.5, color: C.BRICK, margin: 0,
    });
    s.addShape("line", {
      x: M + 6.98 + 2.33 * 0.78, y: 1.98, w: 0, h: 1.94,
      line: { color: C.BRICK, width: 0.8, dashType: "dash" },
    });

    T.card(s, M, 3.40, 5.9, 2.76, { fill: C.WHITE, line: C.LINE });
    s.addText("机制拆分能做到什么、不能做到什么", {
      x: M + 0.2, y: 3.54, w: 5.4, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.INK, margin: 0,
    });
    T.bullets(s, [
      "只替换 N、保留原命中率：代数上可使 21/30 低于 2.33。",
      "只替换 green-rate、保留原 N：可使 30/30 低于阈值。",
      "这些是数值充分性，不是对真实文本的因果识别。",
      "实际保存记录中，30 个合并文本 G=0，z=−0.57735。",
    ], M + 0.2, 3.90, 5.4, 2.1, { fontSize: 9.9, spaceAfter: 7 });

    T.card(s, M + 6.22, 4.14, 5.88, 2.02, { fill: C.AMBER_L, line: C.AMBER_L });
    s.addText("接口差异必须单独登记", {
      x: M + 6.42, y: 4.26, w: 5.3, h: 0.26,
      fontFace: FONT, fontSize: 11, bold: true, color: C.AMBER, margin: 0,
    });
    T.bullets(s, [
      "官方直接 AMR 入口对 N<2 返回 NaN。",
      "预解析入口对 N=1 仍计算公式。",
      "历史 runner 与两者都不能混称为“官方检测结果”。",
    ], M + 6.42, 4.60, 5.3, 1.42, { fontSize: 9.8, spaceAfter: 6 });
    T.takeaway(s, "N=1 的失败是统计合同的结果；这既让现象更可靠，也限制了把它说成 AMR 语义机制的空间。", C.AMBER, C.AMBER_L);
    T.footer(s, 17);
  }

  // ---------------- 18 PLAN J ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PLAN J ｜ SPECIFICITY", "跨水印对照：这不是通用去水印方法", "同一套句界重组方法，对三种水印系统分别测试");
    T.table(s, [
      ["系统", "水印机制", "无反馈 Valid ASR", "解释"],
      ["SWAN", "AMR 模板 + 句级聚合", "29/30 ｜ 96.7%", "与句级检测管线相容"],
      ["KGW", "token 级 green-list", "0/30 ｜ 0%", "句界不改变 token 证据"],
      ["SynthID-Text", "tournament 采样", "1/30 ｜ 3.3%", "接近偶发"],
    ], {
      y: 1.62, colW: [2.4, 3.5, 3.2, 3.0], fontSize: 10.5, rowH: 0.56,
      align: ["left", "left", "center", "left"],
    });
    T.card(s, M, 3.72, 5.9, 2.46, { fill: C.WHITE, line: C.LINE });
    s.addText("与更强重写基线的比较", {
      x: M + 0.2, y: 3.86, w: 5.2, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.INK, margin: 0,
    });
    const bars = [
      ["SIRA-adapted", "13/30", 0.433, C.MUTED],
      ["完整 Plan E", "16/30", 0.533, C.AMBER],
      ["仅句界重组", "30/30", 1.0, C.TEAL],
    ];
    bars.forEach((b, i) => {
      const y = 4.26 + i * 0.56;
      s.addText(b[0], { x: M + 0.2, y, w: 1.7, h: 0.24, fontFace: FONT, fontSize: 9.5, color: C.INK, margin: 0 });
      s.addShape("roundRect", {
        x: M + 1.95, y: y + 0.02, w: b[2] * 2.6, h: 0.2,
        fill: { color: b[3] }, line: { color: b[3], width: 0 }, rectRadius: 0.04,
      });
      s.addText(b[1], { x: M + 4.65, y, w: 0.8, h: 0.24, fontFace: FONT, fontSize: 9.5, bold: true, color: C.INK, margin: 0 });
    });

    T.card(s, M + 6.22, 3.72, 5.88, 2.46, { fill: C.BRICK_L, line: C.BRICK_L });
    s.addText("主张边界", {
      x: M + 6.42, y: 3.86, w: 4.0, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.BRICK, margin: 0,
    });
    T.bullets(s, [
      "三组水印文本的长度与生成模型没有完全匹配。",
      "因此只能界定“条件性系统特异”，不能单独证明强特异性。",
      "SIRA 是本地适配，不是原论文官方等价复现。",
    ], M + 6.42, 4.22, 5.3, 1.7, { fontSize: 10, spaceAfter: 8 });
    T.takeaway(s, "跨系统结果把主张从“通用水印移除”收回到“与句级聚合管线相容的系统性接口问题”。");
    T.footer(s, 18);
  }

  // ---------------- 19 PLAN K ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PLAN K ｜ DEFENSE NEGATIVE RESULTS", "防御探索：四条路线都没有过门", "负结果同样是结果，且限定了后续设计空间");
    const rows = [
      ["局部覆盖 + 局部精度 + 实例互斥", "三种图表示均未恢复任何文档", "0 篇", C.BRICK],
      ["模板特异经验尾概率", "原图 4/15、重解析图 2/15", "门 8/15", C.BRICK],
      ["关系锚定 motif 定位", "recall@5：41/56、33/56", "各差 1 个", C.AMBER],
      ["重新分句防御", "有效逃逸 23/30 → 19/30", "p=0.125；FPR 3→5/250", C.BRICK],
    ];
    rows.forEach((r, i) => {
      const y = 1.60 + i * 1.08;
      T.card(s, M, y, W - 2 * M, 0.92, { fill: C.WHITE, line: C.LINE });
      s.addShape("rect", { x: M, y, w: 0.05, h: 0.92, fill: { color: r[3] }, line: { color: r[3], width: 0 } });
      s.addText(r[0], {
        x: M + 0.22, y: y + 0.12, w: 4.5, h: 0.28,
        fontFace: FONT, fontSize: 11, bold: true, color: C.INK, margin: 0,
      });
      s.addText(r[1], {
        x: M + 0.22, y: y + 0.46, w: 6.6, h: 0.3,
        fontFace: FONT, fontSize: 9.2, color: C.MUTED, margin: 0,
      });
      s.addText(r[2], {
        x: M + 7.2, y: y + 0.18, w: 5.4, h: 0.4,
        fontFace: FONT, fontSize: 12, bold: true, color: r[3], align: "right", margin: 0,
      });
    });
    T.card(s, M, 5.96, W - 2 * M, 0.34, { fill: C.TEAL_L, line: C.TEAL_L });
    s.addText("共同结论：仅靠重新聚合、扩大候选范围或局部 motif，无法得到稳定的 segmentation-invariant 防御。", {
      x: M + 0.16, y: 5.96, w: W - 2 * M - 0.3, h: 0.34,
      fontFace: FONT, fontSize: 9.6, color: C.TEAL_D, valign: "middle", margin: 0,
    });
    T.footer(s, 19);
  }

  // ---------------- 20 PLAN L ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PLAN L ｜ COUNT-NEUTRAL AUDIT", "正常长度句数守恒：在调用模型前就停了", "目标是隔离 N 效应，但自然拆分点不存在");
    const steps = [
      ["30 篇短文本", "固定五句", C.TEAL],
      ["23/30", "存在合格相邻合并位置", C.GREEN],
      ["0/30", "找不到满足自然性标准的拆分位置", C.BRICK],
      ["停止", "未调用 parser / detector", C.BRICK],
    ];
    steps.forEach((st, i) => {
      const x = M + i * 3.12;
      T.card(s, x, 1.62, 2.82, 1.32, { fill: i === 3 ? C.BRICK_L : C.CARD, line: i === 3 ? C.BRICK_L : C.LINE });
      s.addText(st[0], {
        x: x + 0.16, y: 1.76, w: 2.5, h: 0.42,
        fontFace: FONT, fontSize: i === 3 ? 18 : 20, bold: true, color: st[2], margin: 0,
      });
      s.addText(st[1], {
        x: x + 0.16, y: 2.20, w: 2.48, h: 0.56,
        fontFace: FONT, fontSize: 8.8, color: C.MUTED, margin: 0, lineSpacingMultiple: 1.12,
      });
      if (i < 3) {
        s.addShape("line", {
          x: x + 2.82, y: 2.28, w: 0.30, h: 0,
          line: { color: C.TEAL, width: 1.4, endArrowType: "triangle" },
        });
      }
    });

    T.card(s, M, 3.22, 6.0, 2.92, { fill: C.WHITE, line: C.LINE });
    s.addText("为什么不能绕过这个停止", {
      x: M + 0.2, y: 3.36, w: 5.2, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.INK, margin: 0,
    });
    T.bullets(s, [
      "计数守恒要求“一处合并 + 一处拆分”，不能只做合并。",
      "没有自然拆分点，继续执行就等于人为制造不自然文本。",
      "跨文档 oracle 批次可形成 144–181 词，但跨主题、质量不合格、端点已知。",
      "这些批次只能作为机制压力测试，不能冒充正常长度自然文档。",
    ], M + 0.2, 3.72, 5.45, 2.2, { fontSize: 10.2, spaceAfter: 8 });

    T.card(s, M + 6.22, 3.22, 5.88, 2.92, { fill: C.AMBER_L, line: C.AMBER_L });
    s.addText("这个停止意味着什么", {
      x: M + 6.42, y: 3.36, w: 4.5, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.AMBER, margin: 0,
    });
    T.bullets(s, [
      "正常长度、质量合格、计分次数不变的句界效应仍未确认。",
      "短文本 A-B-A 不能自动外推到正常长度。",
      "这不是攻击失败的负结论，而是端点没有被检验。",
      "后续两条生成路线正是为了补这个缺口。",
    ], M + 6.42, 3.72, 5.3, 2.2, { fontSize: 10.2, spaceAfter: 8 });
    T.takeaway(s, "项目在这里选择了“记录端点缺失”，而不是用 oracle 批次或调参把缺口包装成成功。", C.AMBER, C.AMBER_L);
    T.footer(s, 20);
  }

  // ---------------- 21 PLAN N-O ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PLAN N–O ｜ NORMAL-LENGTH GENERATION", "两条正常长度生成路线都在检测前进入分支 C", "问题不在攻击，而在“先造出合格正例”");
    T.card(s, M, 1.58, 6.0, 4.26, { fill: C.WHITE, line: C.LINE });
    s.addText("Plan N｜final1 pilot", {
      x: M + 0.2, y: 1.70, w: 4.0, h: 0.3,
      fontFace: FONT, fontSize: 14, bold: true, color: C.TEAL, margin: 0,
    });
    T.bullets(s, [
      "8 个全新 source；3,467 次 DeepSeek 调用全部有确定终态。",
      "8 篇均达到 100–220 词；6 篇通过结构门，2 篇检测单元结构流失。",
      "冻结 baseline 质量标签为 0/6，pair 集合为空，gate = false。",
      "main、神经 parser、S2Match、检测器均未运行。",
    ], M + 0.2, 2.10, 5.5, 2.2, { fontSize: 10.4, spaceAfter: 9 });
    T.card(s, M + 0.2, 4.52, 5.55, 0.98, { fill: C.BRICK_L, line: C.BRICK_L });
    s.addText("结论：当前生成路线未达到 pilot 可行性门 → Branch C", {
      x: M + 0.38, y: 4.52, w: 5.2, h: 0.98,
      fontFace: FONT, fontSize: 10.5, bold: true, color: C.BRICK, valign: "middle", margin: 0,
    });

    T.card(s, M + 6.22, 1.58, 5.88, 4.26, { fill: C.WHITE, line: C.LINE });
    s.addText("Plan O｜source-anchored pilot", {
      x: M + 6.42, y: 1.70, w: 4.8, h: 0.3,
      fontFace: FONT, fontSize: 14, bold: true, color: C.AMBER, margin: 0,
    });
    T.bullets(s, [
      "每篇 10 个生成槽绑定到全新 C4 source 的 10 个句子。",
      "8 篇 × 10 槽；1,891 次调用无 uncertain / invalid。",
      "仅 5/8 完成全部 10 槽并通过结构门，低于预注册 6/8。",
      "60 个完成槽全部 fallback；0 个槽达到 S2Match ≥ 0.75。",
      "质量评审未导出；变换、检测、main 均未运行。",
    ], M + 6.42, 2.10, 5.35, 2.5, { fontSize: 10.2, spaceAfter: 8 });
    T.card(s, M + 6.42, 4.52, 5.5, 0.98, { fill: C.AMBER_L, line: C.AMBER_L });
    s.addText("无计算 closure 复验 3,925 个文件；parser warning 仍是独立停止项。", {
      x: M + 6.60, y: 4.52, w: 5.15, h: 0.98,
      fontFace: FONT, fontSize: 9.8, bold: true, color: C.AMBER, valign: "middle", margin: 0,
    });
    T.takeaway(s, "两条路线都停在“造不出合格正例”，因此不能把结果解释为攻击无效或方法失败。", C.AMBER, C.AMBER_L);
    T.footer(s, 21);
  }

  // ---------------- 22 PLAN P ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "PLAN P ｜ DIRECTED POSITIVE ENGINEERING", "定向正例工程：证明“可同时成立”，但不解锁实验", "单一有利模板 47；不使用 fallback");
    const cards = [
      ["53 词 / 10 句", "10/10 严格注入", "10/10 green；z = 5.4772", "2/3 模型辅助复核"],
      ["126 词 / 20 句", "20/20 严格注入", "20/20 green；z = 7.7460", "2/2 检测盲复核"],
    ];
    cards.forEach((c, i) => {
      const x = M + i * 6.12;
      T.card(s, x, 1.58, 5.98, 1.86, { fill: C.GREEN_L, line: C.GREEN_L });
      s.addText(c[0], {
        x: x + 0.2, y: 1.72, w: 3.0, h: 0.34,
        fontFace: FONT, fontSize: 16, bold: true, color: C.GREEN, margin: 0,
      });
      T.bullets(s, [c[1], c[2], c[3]], x + 0.2, 2.14, 5.5, 1.1, { fontSize: 9.8, spaceAfter: 5 });
    });
    T.card(s, M, 3.62, 6.0, 2.5, { fill: C.WHITE, line: C.LINE });
    s.addText("但边界预检仍然失败", {
      x: M + 0.2, y: 3.74, w: 5.2, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.BRICK, margin: 0,
    });
    T.bullets(s, [
      "四个自然合并边界之外，找不到合格的自然句内拆分点。",
      "标准 C0 → C2 如实记为 construction failure。",
      "辅助 R0/R1 保持 N=19，green 从 19/19 改为 18/19，仍远高于阈值。",
    ], M + 0.2, 4.10, 5.45, 1.8, { fontSize: 10.2, spaceAfter: 8 });

    T.card(s, M + 6.22, 3.62, 5.88, 2.5, { fill: C.WHITE, line: C.LINE });
    s.addText("第二个 source 的单槽预检", {
      x: M + 6.42, y: 3.74, w: 5.3, h: 0.28,
      fontFace: FONT, fontSize: 11.5, bold: true, color: C.AMBER, margin: 0,
    });
    T.bullets(s, [
      "全新 source：21 槽方案先因 PROPN 门实现错误停止。",
      "修正后 30 个候选只有 3 个进入官方 parser/S2Match。",
      "最高 S2Match 0.5625 < 0.75；单槽 0/1 accepted 后停止。",
    ], M + 6.42, 4.10, 5.3, 1.8, { fontSize: 10.2, spaceAfter: 8 });
    T.takeaway(s, "只关闭了若干工程可行性疑问；没有正式 cohort、独立 FPR 或防御效果，也没有补出 CL04–CL08。");
    T.footer(s, 22);
  }

  // ---------------- 23 BRANCH C ----------------
  {
    const s = T.blank(pptx);
    T.header(s, "BRANCH C ｜ SCOPE", "第一篇收口：允许与禁止的主张", "范围受限的系统审计，不是通用攻击或通用防御");
    T.card(s, M, 1.58, 6.0, 4.30, { fill: C.GREEN_L, line: C.GREEN_L });
    s.addText("可以主张", {
      x: M + 0.2, y: 1.72, w: 3.0, h: 0.3,
      fontFace: FONT, fontSize: 15, bold: true, color: C.GREEN, margin: 0,
    });
    T.bullets(s, [
      "短文本、固定模板库、词与词序不变时，句界可逆地改变 SWAN 检测判定。",
      "N=1 的统计上界足以解释该条件下的失败。",
      "句界重组对 SWAN 有效、对 KGW/SynthID 基本无效（条件性对照）。",
      "两类局部评分检测器的 exact DP 算法正确性。",
      "SemStamp v17 detector health 通过。",
    ], M + 0.2, 2.12, 5.45, 3.4, { fontSize: 10.4, spaceAfter: 9 });

    T.card(s, M + 6.22, 1.58, 5.88, 4.30, { fill: C.BRICK_L, line: C.BRICK_L });
    s.addText("不能主张", {
      x: M + 6.42, y: 1.72, w: 3.0, h: 0.3,
      fontFace: FONT, fontSize: 15, bold: true, color: C.BRICK, margin: 0,
    });
    T.bullets(s, [
      "正常长度、质量合格、计分次数守恒的句界效应。",
      "独立真人语义质量或条件特异 FPR。",
      "AMR 特异性机制已被因果识别。",
      "稳定、可部署的 segmentation-invariant 防御。",
      "真实文本的完整 certified rate 或防御提升。",
    ], M + 6.42, 2.12, 5.3, 3.4, { fontSize: 10.4, spaceAfter: 9 });

    s.addText("投稿口径：主会立即投稿 No-Go；TMLR 为唯一同行评审目标，Conditional-Go。", {
      x: M, y: 6.02, w: W - 2 * M, h: 0.3,
      fontFace: FONT, fontSize: 11, bold: true, color: C.TEAL_D, margin: 0,
    });
    T.footer(s, 23);
  }
}

module.exports = { add };
