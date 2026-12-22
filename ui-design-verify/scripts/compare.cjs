#!/usr/bin/env node
'use strict';

const fs = require('node:fs');
const path = require('node:path');

const settings = {
  locale: 'zh-CN', timezoneId: 'Asia/Shanghai', deviceScaleFactor: 1,
  colorScheme: 'light', reducedMotion: 'reduce', acceptDownloads: false,
};
const sides = ['reference', 'actual'];
const text = value => typeof value === 'string' && value.trim().length > 0;
const fields = (obj, keys) => obj && typeof obj === 'object' && !Array.isArray(obj)
  && Object.keys(obj).every(k => keys.includes(k));

function validate(config) {
  if (!fields(config, ['version', 'cases']) || config.version !== 'v1'
      || !Array.isArray(config.cases) || !config.cases.length) {
    throw Error('需要 version 为 v1 且 cases 非空的 JSON 配置');
  }
  const ids = new Set();
  for (const [i, c] of config.cases.entries()) {
    const label = 'cases[' + i + ']';
    if (!fields(c, ['id', 'width', 'height', ...sides]) || typeof c.id !== 'string'
        || !/^[a-zA-Z0-9][a-zA-Z0-9_-]{0,79}$/.test(c.id) || ids.has(c.id.toLowerCase())) {
      throw Error(label + ' 字段错误或 id 不合规、重复');
    }
    ids.add(c.id.toLowerCase());
    if (![c.width, c.height].every(n => Number.isInteger(n) && n > 0 && n <= 4096)) {
      throw Error(label + ' 视口宽高须为 1 到 4096 的整数');
    }
    for (const side of sides) {
      const spec = c[side];
      if (!fields(spec, ['url', 'ready', 'steps']) || !text(spec.ready)
          || !text(spec.url) || !URL.canParse(spec.url)) {
        throw Error(label + '.' + side + ' 需要有效 url 和 ready 选择器');
      }
      const url = new URL(spec.url);
      if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password
          || /(?:^|[?&#])(?:access_token|token|api[_-]?key|password|secret|authorization)=/i.test(url.search + url.hash)) {
        throw Error(label + '.' + side + ' 仅支持不含凭据的 HTTP(S) 页面');
      }
      if (spec.steps !== undefined && (!Array.isArray(spec.steps) || !spec.steps.every(step =>
        fields(step, ['click', 'visible']) && Object.keys(step).length === 1 && text(Object.values(step)[0])))) {
        throw Error(label + '.' + side + ' 每步仅允许一个 click 或 visible 选择器');
      }
    }
  }
}

// 避免把站点返回的页面内容、URL 或会话信息写入错误日志。
async function capture(browser, spec, viewport, image, out) {
  const result = { image: null, errors: [] };
  let context;
  let stage = '创建上下文';
  try {
    context = await browser.newContext({ ...settings, viewport });
    context.setDefaultTimeout(10000);
    const page = await context.newPage();
    page.on('pageerror', e => result.errors.push('页面未捕获异常 ' +
      (/^(Type|Syntax|Reference|Range|URI|Eval)?Error$/.test(e.name) ? e.name : 'Error')));
    stage = '打开页面';
    page.on('response', response => {
      if (response.status() >= 400 && response.request().isNavigationRequest()
          && response.frame() === page.mainFrame()) result.errors.push('导航失败 HTTP ' + response.status());
    });
    const response = await page.goto(spec.url, { waitUntil: 'load' });
    if (!response?.ok()) {
      if (!result.errors.length) result.errors.push('导航失败 HTTP ' + (response?.status() ?? '无响应'));
      return result;
    }
    stage = '等待 ready';
    await page.locator('css=' + spec.ready).waitFor({ state: 'visible' });
    for (const [i, step] of (spec.steps ?? []).entries()) {
      const [action, selector] = Object.entries(step)[0];
      stage = '步骤 ' + (i + 1) + ' ' + action;
      const locator = page.locator('css=' + selector);
      if (action === 'click') await locator.click();
      else await locator.waitFor({ state: 'visible' });
    }
    stage = '等待字体';
    await page.waitForFunction(async () => { await document.fonts.ready; return true; });
    stage = '截图';
    const png = await page.screenshot({ animations: 'disabled', caret: 'hide', scale: 'css' });
    fs.writeFileSync(path.join(out, image), png, { flag: 'wx' });
    result.image = image;
  } catch (e) {
    result.errors.push(stage + (e.name === 'TimeoutError' ? '超时' : '失败'));
  } finally {
    if (context) await context.close().catch(() => result.errors.push('关闭上下文失败'));
  }
  return result;
}

function compare(out, c) {
  const { PNG } = require('pngjs');
  const [reference, actual] = sides.map(side =>
    PNG.sync.read(fs.readFileSync(path.join(out, c[side].image))));
  if (![reference, actual].every(p => p.width === c.width && p.height === c.height)) {
    throw Error('截图尺寸与视口不匹配');
  }
  const totalPixels = c.width * c.height;
  const diff = new PNG({ width: c.width, height: c.height });
  let changedPixels = 0;
  for (let i = 0; i < totalPixels * 4; i += 4) {
    if (reference.data.readUInt32BE(i) !== actual.data.readUInt32BE(i)) {
      diff.data.writeUInt32BE(0xe00045ff, i);
      changedPixels++;
    } else {
      const shade = 195 + Math.round(actual.data[i + 1] * 60 / 255);
      diff.data.fill(shade, i, i + 3);
      diff.data[i + 3] = 255;
    }
  }
  const image = 'diff/' + c.id + '.png';
  fs.writeFileSync(path.join(out, image), PNG.sync.write(diff), { flag: 'wx' });
  return { image, changedPixels, totalPixels, ratio: changedPixels / totalPixels };
}

function report(data) {
  const lines = ['# 界面对照报告', '',
    '仅比较视口截图。红色表示 RGBA 逐像素有差异，比例仅供定位。仍需人工核对布局、字体、交互与状态。', '',
    '浏览器 Chromium ' + data.browser + ' · zh-CN · Asia/Shanghai · DPR 1 · 浅色', '',
    '| 场景 | 视口 | 设计 | 实现 | 差异 | 变化像素 | 运行问题 |',
    '| --- | --- | --- | --- | --- | --- | --- |'];
  const link = obj => obj?.image ? '[查看](' + obj.image + ')' : '—';
  for (const c of data.cases) {
    const counts = c.diff ? c.diff.changedPixels + ' / ' + c.diff.totalPixels +
      ' (' + (100 * c.diff.ratio).toFixed(3) + '%)' : '未比较';
    const issues = sides.flatMap(s => c[s].errors.map(e => s + ' ' + e)).concat(c.errors);
    lines.push('| ' + [c.id, c.width + '×' + c.height, link(c.reference), link(c.actual),
      link(c.diff), counts, issues.join('、') || '无'].join(' | ') + ' |');
  }
  return lines.join('\n') + '\n';
}

async function main(args) {
  if (args.length !== 2) throw Error('用法 node compare.cjs <cases.json> <新输出目录>');
  const [input, out] = args;
  let config;
  try { config = JSON.parse(fs.readFileSync(input, 'utf8')); }
  catch { throw Error('无法读取 JSON 配置'); }
  validate(config);
  require.resolve('pngjs');
  const { chromium } = require('playwright');
  fs.mkdirSync(out, { mode: 0o700 });
  for (const dir of [...sides, 'diff']) fs.mkdirSync(path.join(out, dir));
  const data = { version: config.version, settings, browser: '未启动', cases: [] };
  let browser;
  try {
    browser = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });
    data.browser = browser.version();
  } catch {
    process.exitCode = 1;
  }
  try {
    for (const spec of config.cases) {
      const { id, width, height } = spec;
      const c = { id, width, height, errors: [], diff: null };
      data.cases.push(c);
      for (const side of sides) {
        c[side] = browser
          ? await capture(browser, spec[side], { width, height }, side + '/' + id + '.png', out)
          : { image: null, errors: ['浏览器未启动，请检查 Chromium 或 CHROME_PATH'] };
      }
      if (sides.every(s => c[s].image && !c[s].errors.length)) {
        try { c.diff = compare(out, c); }
        catch (e) { c.errors.push('生成差异图失败，请检查截图尺寸和文件权限'); }
      }
      if (!c.diff) process.exitCode = 1;
    }
  } finally {
    await browser?.close();
    fs.writeFileSync(path.join(out, 'results.json'), JSON.stringify(data, null, 2) + '\n', { flag: 'wx' });
    fs.writeFileSync(path.join(out, 'report.md'), report(data), { flag: 'wx' });
  }
  console.log(path.join(out, 'report.md'));
}

main(process.argv.slice(2)).catch(e => {
  console.error(e.code === 'EEXIST' ? '输出目录已存在，请指定新目录' : e.message);
  process.exitCode = 2;
});
