"use strict";

const pptxgen = require("pptxgenjs");
const { warnIfSlideHasOverlaps, warnIfSlideElementsOutOfBounds } = require("./pptxgenjs_helpers");

const part1 = require("./part1");
const part2 = require("./part2");
const part3 = require("./part3");
const part4 = require("./part4");

async function main() {
  const pptx = new pptxgen();
  pptx.layout = "LAYOUT_WIDE";
  pptx.author = "AMR / SWAN 研究组";
  pptx.company = "内部汇报";
  pptx.subject = "句级语义水印的划分依赖性：条件审计、可逆反例与限定范围内的精确最坏分数";
  pptx.title = "AMR / SWAN 句界水印研究汇报";
  pptx.lang = "zh-CN";
  pptx.theme = {
    headFontFace: "Hiragino Sans GB",
    bodyFontFace: "Hiragino Sans GB",
    lang: "zh-CN",
  };

  part1.add(pptx);
  part2.add(pptx);
  part3.add(pptx);
  part4.add(pptx);

  const slides = pptx._slides || [];
  slides.forEach((s) => {
    warnIfSlideHasOverlaps(s, pptx);
    warnIfSlideElementsOutOfBounds(s, pptx);
  });

  const out = "AMR_SWAN_句界水印研究汇报_20261108.pptx";
  await pptx.writeFile({ fileName: out });
  console.log(`Wrote ${out} with ${slides.length} slides.`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
