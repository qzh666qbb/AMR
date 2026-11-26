"use strict";

const C = {
  INK: "12263A",
  INK2: "1B3550",
  MUTED: "5B6B7C",
  TEAL: "126E7E",
  TEAL_D: "0B4F5C",
  TEAL_L: "E2F0F2",
  BRICK: "A6473B",
  BRICK_L: "F5E7E3",
  GREEN: "2E6B4F",
  GREEN_L: "E3EFE8",
  AMBER: "A5782C",
  AMBER_L: "F7EEDC",
  LINE: "D9DFE6",
  CARD: "F5F7F9",
  WHITE: "FFFFFF",
  DARK_LINE: "2A4560",
  DARK_MUTED: "A9BAC9",
};

const FONT = "Hiragino Sans GB";
const W = 13.333;
const H = 7.5;
const M = 0.62;

function blank(pptx, bg = C.WHITE) {
  const s = pptx.addSlide();
  s.background = { color: bg };
  return s;
}

function header(s, section, title, subtitle) {
  s.addText(section, {
    x: M, y: 0.26, w: W - 2 * M, h: 0.2,
    fontFace: FONT, fontSize: 8.5, color: C.TEAL, bold: true,
    charSpacing: 1.4, margin: 0,
  });
  s.addText(title, {
    x: M, y: 0.44, w: W - 2 * M, h: 0.58,
    fontFace: FONT, fontSize: 23, color: C.INK, bold: true,
    valign: "middle", margin: 0,
  });
  if (subtitle) {
    s.addText(subtitle, {
      x: M, y: 1.04, w: W - 2 * M, h: 0.24,
      fontFace: FONT, fontSize: 10, color: C.MUTED, margin: 0,
    });
  }
  s.addShape("rect", {
    x: M, y: 1.36, w: W - 2 * M, h: 0.012,
    fill: { color: C.LINE }, line: { color: C.LINE, width: 0 },
  });
}

function footer(s, page) {
  s.addShape("rect", {
    x: M, y: 7.08, w: W - 2 * M, h: 0.008,
    fill: { color: C.LINE }, line: { color: C.LINE, width: 0 },
  });
  s.addText("AMR / SWAN 句界水印研究 · 内部汇报", {
    x: M, y: 7.12, w: 6.5, h: 0.2,
    fontFace: FONT, fontSize: 7.5, color: C.MUTED, margin: 0,
  });
  s.addText(String(page).padStart(2, "0"), {
    x: W - M - 0.6, y: 7.12, w: 0.6, h: 0.2,
    fontFace: FONT, fontSize: 8, color: C.MUTED, align: "right", margin: 0,
  });
}

function darkFooter(s, page) {
  s.addText("AMR / SWAN 句界水印研究 · 内部汇报", {
    x: M, y: 7.12, w: 6.5, h: 0.2,
    fontFace: FONT, fontSize: 7.5, color: C.DARK_MUTED, margin: 0,
  });
  s.addText(String(page).padStart(2, "0"), {
    x: W - M - 0.6, y: 7.12, w: 0.6, h: 0.2,
    fontFace: FONT, fontSize: 8, color: C.DARK_MUTED, align: "right", margin: 0,
  });
}

function takeaway(s, text, accent = C.TEAL, fill = C.TEAL_L) {
  s.addShape("roundRect", {
    x: M, y: 6.44, w: W - 2 * M, h: 0.52,
    fill: { color: fill }, line: { color: fill, width: 0 }, rectRadius: 0.05,
  });
  s.addText("结论", {
    x: M + 0.14, y: 6.44, w: 0.52, h: 0.52,
    fontFace: FONT, fontSize: 9, bold: true, color: accent,
    valign: "middle", margin: 0,
  });
  s.addText(text, {
    x: M + 0.68, y: 6.44, w: W - 2 * M - 0.84, h: 0.52,
    fontFace: FONT, fontSize: 10.2, color: C.INK, valign: "middle", margin: 0,
  });
}

function card(s, x, y, w, h, opts = {}) {
  const fill = opts.fill || C.CARD;
  const line = opts.line || fill;
  s.addShape("roundRect", {
    x, y, w, h,
    fill: { color: fill },
    line: { color: line, width: opts.lineWidth || 0.75 },
    rectRadius: opts.radius || 0.06,
  });
}

function stat(s, x, y, w, h, opts) {
  const accent = opts.accent || C.TEAL;
  card(s, x, y, w, h, { fill: opts.fill || C.WHITE, line: C.LINE });
  s.addShape("rect", {
    x, y, w: 0.06, h,
    fill: { color: accent }, line: { color: accent, width: 0 },
  });
  s.addText(opts.label, {
    x: x + 0.18, y: y + 0.14, w: w - 0.3, h: 0.22,
    fontFace: FONT, fontSize: 8.8, color: C.MUTED, margin: 0,
  });
  s.addText([
    { text: opts.value, options: { fontSize: opts.valueSize || 27, bold: true, color: accent } },
    ...(opts.unit ? [{ text: " " + opts.unit, options: { fontSize: 11, color: accent } }] : []),
  ], {
    x: x + 0.16, y: y + 0.38, w: w - 0.28, h: 0.6,
    fontFace: FONT, valign: "middle", margin: 0,
  });
  if (opts.note) {
    s.addText(opts.note, {
      x: x + 0.18, y: y + h - 0.44, w: w - 0.32, h: 0.34,
      fontFace: FONT, fontSize: 8.2, color: C.MUTED, margin: 0,
      valign: "bottom",
    });
  }
}

function bullets(s, items, x, y, w, h, opts = {}) {
  const fontSize = opts.fontSize || 12.5;
  const color = opts.color || C.INK;
  const runs = items.map((it) => {
    if (typeof it === "string") {
      return {
        text: it,
        options: {
          bullet: { code: "2022", indent: 14 },
          breakLine: true,
          paraSpaceAfter: opts.spaceAfter === undefined ? 7 : opts.spaceAfter,
        },
      };
    }
    return {
      text: it.t,
      options: {
        bullet: it.noBullet ? undefined : { code: "2022", indent: 14 },
        breakLine: true,
        paraSpaceAfter: it.spaceAfter === undefined ? 7 : it.spaceAfter,
        bold: !!it.bold,
        color: it.color || color,
        fontSize: it.size || fontSize,
      },
    };
  });
  s.addText(runs, {
    x, y, w, h, fontFace: FONT, fontSize, color,
    valign: "top", margin: 0, lineSpacingMultiple: opts.leading || 1.12,
  });
}

function numbered(s, items, x, y, w, h, opts = {}) {
  const fontSize = opts.fontSize || 12;
  const gap = opts.gap || 0.72;
  items.forEach((it, i) => {
    const yy = y + i * gap;
    s.addShape("ellipse", {
      x, y: yy + 0.02, w: 0.32, h: 0.32,
      fill: { color: opts.accent || C.TEAL }, line: { color: opts.accent || C.TEAL, width: 0 },
    });
    s.addText(String(i + 1), {
      x, y: yy + 0.02, w: 0.32, h: 0.32,
      fontFace: FONT, fontSize: 9, bold: true, color: C.WHITE,
      align: "center", valign: "middle", margin: 0,
    });
    s.addText(it.t, {
      x: x + 0.46, y: yy - 0.02, w: w - 0.46, h: gap - 0.06,
      fontFace: FONT, fontSize, color: it.color || C.INK, margin: 0,
      valign: "top", lineSpacingMultiple: 1.1,
    });
    if (it.note) {
      s.addText(it.note, {
        x: x + 0.46, y: yy + 0.22, w: w - 0.46, h: 0.26,
        fontFace: FONT, fontSize: 8.5, color: C.MUTED, margin: 0,
      });
    }
  });
}

function chip(s, x, y, w, text, opts = {}) {
  const h = opts.h || 0.3;
  const fill = opts.fill || C.TEAL_L;
  const color = opts.color || C.TEAL_D;
  s.addShape("roundRect", {
    x, y, w, h, fill: { color: fill }, line: { color: fill, width: 0 }, rectRadius: 0.15,
  });
  s.addText(text, {
    x, y, w, h, fontFace: FONT, fontSize: opts.fontSize || 8.5,
    bold: true, color, align: "center", valign: "middle", margin: 0,
  });
}

function table(s, rows, opts = {}) {
  const x = opts.x === undefined ? M : opts.x;
  const y = opts.y === undefined ? 1.58 : opts.y;
  const w = opts.w === undefined ? W - 2 * M : opts.w;
  const fontSize = opts.fontSize || 10;
  const headerFill = opts.headerFill || C.INK;
  const colW = opts.colW;
  const body = rows.map((row, r) =>
    row.map((cell, c) => {
      if (cell && typeof cell === "object") return cell;
      return {
        text: String(cell),
        options: {
          fontFace: FONT,
          fontSize,
          color: r === 0 ? C.WHITE : C.INK,
          bold: r === 0,
          fill: { color: r === 0 ? headerFill : (r % 2 === 0 ? C.CARD : C.WHITE) },
          valign: "middle",
          margin: [0.05, 0.08, 0.05, 0.08],
          align: opts.align && opts.align[c] ? opts.align[c] : (r === 0 ? "center" : "left"),
        },
      };
    })
  );
  s.addTable(body, {
    x, y, w,
    colW,
    rowH: opts.rowH || 0.34,
    border: { type: "solid", color: C.LINE, pt: 0.5 },
    autoPage: false,
  });
}

function note(s, text, x, y, w, opts = {}) {
  s.addText(text, {
    x, y, w, h: opts.h || 0.3,
    fontFace: FONT, fontSize: opts.fontSize || 8.5,
    color: opts.color || C.MUTED, margin: 0,
    italic: opts.italic || false, lineSpacingMultiple: 1.1,
  });
}

function source(s, text) {
  s.addText(text, {
    x: M, y: 6.14, w: W - 2 * M, h: 0.22,
    fontFace: FONT, fontSize: 7.6, color: C.MUTED, margin: 0,
  });
}

function section(pptx, num, title, desc, items, page) {
  const s = blank(pptx, C.INK);
  s.addText(num, {
    x: 0.62, y: 0.55, w: 2.4, h: 1.9,
    fontFace: FONT, fontSize: 96, bold: true, color: C.INK2, margin: 0,
  });
  s.addText("PART", {
    x: 0.68, y: 0.42, w: 1.2, h: 0.2,
    fontFace: FONT, fontSize: 8, bold: true, color: C.TEAL, charSpacing: 2, margin: 0,
  });
  s.addText(title, {
    x: 2.55, y: 0.95, w: 9.9, h: 0.8,
    fontFace: FONT, fontSize: 34, bold: true, color: C.WHITE, valign: "middle", margin: 0,
  });
  s.addShape("rect", {
    x: 2.6, y: 1.9, w: 1.4, h: 0.04,
    fill: { color: C.TEAL }, line: { color: C.TEAL, width: 0 },
  });
  s.addText(desc, {
    x: 2.6, y: 2.2, w: 9.5, h: 1.0,
    fontFace: FONT, fontSize: 13, color: C.DARK_MUTED, margin: 0,
    lineSpacingMultiple: 1.35,
  });
  items.forEach((it, i) => {
    const x = 2.6 + i * 3.25;
    s.addText(String(i + 1).padStart(2, "0"), {
      x, y: 4.55, w: 0.5, h: 0.3,
      fontFace: FONT, fontSize: 10, bold: true, color: C.TEAL, margin: 0,
    });
    s.addText(it, {
      x, y: 4.9, w: 2.95, h: 1.2,
      fontFace: FONT, fontSize: 11, color: C.WHITE, margin: 0, lineSpacingMultiple: 1.25,
    });
  });
  s.addShape("rect", {
    x: 0.62, y: 6.78, w: 12.09, h: 0.008,
    fill: { color: C.DARK_LINE }, line: { color: C.DARK_LINE, width: 0 },
  });
  darkFooter(s, page);
  return s;
}

module.exports = {
  C, FONT, W, H, M,
  blank, header, footer, darkFooter, takeaway, card, stat, bullets,
  numbered, chip, table, note, source, section,
};
