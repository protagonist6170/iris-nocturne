// Optional GUI check against an isolated VS Code instance with a CDP port.
// Playwright is supplied by the validation environment, never the shipped VSIX.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs/promises');
const path = require('node:path');
const {parseArgs} = require('node:util');
const {chromium} = require('playwright');

const {values} = parseArgs({options: {
  root: {type: 'string'},
  output: {type: 'string'},
  endpoint: {type: 'string', default: 'http://127.0.0.1:9333'},
  'require-onboarding': {type: 'boolean', default: false},
  'check-sidebar-border': {type: 'boolean', default: false},
  'check-tree-rows': {type: 'boolean', default: false},
}});

async function explorerRowColors(page) {
  const tree = page.locator('.explorer-folders-view [role="tree"]');
  const row = tree.getByRole('treeitem', {name: 'README.md', exact: true});
  const samples = [];
  async function sample(name, target, expected, property = 'backgroundColor') {
    const observation = await target.evaluate((element, {property, expected}) => {
      const reference = document.createElement('span').style;
      reference[property] = expected;
      return {actual: getComputedStyle(element)[property], expected: reference[property]};
    }, {property, expected});
    samples.push({name, ...observation});
  }

  await tree.waitFor();
  // Select a different file so the probe also works on a second run.
  await tree.getByRole('treeitem', {name: 'pipeline.py', exact: true}).click();
  await page.mouse.move(0, 0);
  await sample('ordinary row', row, 'rgba(0, 0, 0, 0)');
  await row.hover();
  await sample('hover', row, '#A8A2EC1C');
  await row.click();
  await tree.focus();
  await page.mouse.move(0, 0);
  await sample('active selection', row, '#9DA9FF30');
  await row.hover();
  await sample('hover on active selection', row, '#9DA9FF30');
  await tree.evaluate(element => element.blur());
  assert.equal(await row.getAttribute('aria-selected'), 'true', 'The row must stay selected after blur');
  await sample('hover on inactive selection', row, '#9DA9FF18');
  await page.mouse.move(0, 0);
  await sample('inactive selection', row, '#9DA9FF18');

  await tree.press('ArrowDown');
  const focused = tree.locator('[role="treeitem"].focused');
  assert.equal(await focused.getAttribute('aria-selected'), 'false', 'ArrowDown must focus an unselected row');
  await sample('keyboard focus', focused, '#9DA9FF24');
  await sample('keyboard focus outline color', focused, '#9DA9FF', 'outlineColor');
  await sample('keyboard focus outline style', focused, 'solid', 'outlineStyle');
  await sample('keyboard focus outline width', focused, '1px', 'outlineWidth');

  // Apply VS Code's drop markers to the selected row without moving a file.
  const drops = await row.evaluate(element => {
    const rows = element.closest('.monaco-list-rows');
    const list = element.closest('[role="tree"]');
    const layers = () => [list, rows, element].map(node => getComputedStyle(node).backgroundColor)
      .filter(color => color !== 'rgba(0, 0, 0, 0)');
    const reference = document.createElement('span').style;
    reference.color = '#9DA9FF40';
    const observations = [];
    for (const [name, targets] of [
      ['selected row', [element]], ['rows container', [rows]],
      ['tree', [list]], ['tree and rows container', [list, rows]],
    ]) {
      try {
        for (const target of targets) target.classList.add('drop-target');
        observations.push({name: 'drop on ' + name, actual: layers().join(' + '), expected: reference.color});
      } finally {
        for (const target of targets) target.classList.remove('drop-target');
      }
    }
    return observations;
  });
  return [...samples, ...drops];
}

// Sample the rendered stroke: computed border colors cannot expose a clipped corner.
async function sidebarBorderVariation(screenshot) {
  const rail = document.querySelector('.part.activitybar');
  const sidebar = document.querySelector('.part.sidebar');
  const a = rail.getBoundingClientRect();
  const b = sidebar.getBoundingClientRect();
  const left = rail.classList.contains('left');
  const join = left ? a.right : a.left;
  const stroke = parseFloat(getComputedStyle(rail).borderTopWidth);
  if (!a.width || !b.width || !stroke || a.top !== b.top || join !== (left ? b.left : b.right)) {
    throw new Error('Show the vertical activity bar beside the sidebar with aligned top borders.');
  }
  const image = new Image();
  image.src = 'data:image/png;base64,' + screenshot;
  await image.decode();
  const scale = image.naturalWidth / window.innerWidth;
  const canvas = document.createElement('canvas');
  canvas.width = Math.round(8 * scale);
  canvas.height = Math.max(1, Math.round(stroke * scale));
  const ctx = canvas.getContext('2d');
  ctx.drawImage(image, -Math.round((join - 4) * scale), -Math.round(a.top * scale));
  let maxDelta = 0;
  for (let y = 0; y < canvas.height; y++) {
    const {data} = ctx.getImageData(0, y, canvas.width, 1);
    for (let i = 4; i < data.length; i++) {
      maxDelta = Math.max(maxDelta, Math.abs(data[i] - data[i % 4]));
    }
  }
  return maxDelta;
}

async function main() {
  assert.ok(values.root && values.output, 'Pass --root and --output for an isolated validation run');
  const root = await fs.realpath(values.root);
  assert.notEqual(root, path.parse(root).root, 'Use a dedicated validation directory');
  await fs.mkdir(values.output, {recursive: true});
  const browser = await chromium.connectOverCDP(values.endpoint);
  try {
    const page = browser.contexts().flatMap((context) => context.pages()).find((candidate) => {
      const url = decodeURIComponent(candidate.url());
      return url.includes(root + path.sep) && url.includes('/workbench.html');
    });
    assert.ok(page, 'The running workbench must be inside --root, never the daily application');
    await page.locator('.monaco-workbench').waitFor();
    if (values['require-onboarding']) await page.locator('.onboarding-a-card').waitFor();
    const result = await page.evaluate(() => {
      const workbench = document.querySelector('.monaco-workbench');
      const host = document.createElement('div');
      host.dataset.irisSurfaceProbe = '';
      host.style.cssText = 'position:fixed;left:-10000px;top:0;width:500px;pointer-events:none';
      // These inert fixtures exercise VS Code's installed CSS in the real
      // workbench cascade without signing in or starting microphone capture.
      // Both references come from the native theme, outside the probe fixtures.
      const native = getComputedStyle(workbench);
      const nativeColor = (variable) => {
        const style = document.createElement('span').style;
        style.color = native.getPropertyValue(variable).trim();
        if (!style.color.startsWith('rgb(')) throw new Error(`Expected an opaque native color for ${variable}`);
        return style.color;
      };
      const floatingSurface = nativeColor('--vscode-welcomePage-tileBackground');
      const stickyBackground = nativeColor('--vscode-editorStickyScroll-background');
      const fixtures = [
        ['dictation', ['part editor', 'monaco-editor', 'editor-dictation-widget'], floatingSurface],
        ['inline-chat', ['part editor', 'monaco-editor', 'inline-chat-content-widget'], floatingSurface],
        ['terminal-voice', ['part panel', 'terminal', 'terminal-voice'], floatingSurface],
        ['action-list', ['action-widget'], floatingSurface],
        ['browser-pause-message', ['part editor', 'browser-root', 'browser-overlay-paused-message'], floatingSurface],
        ['notebook-sticky', ['part editor', 'notebookOverlay', 'notebook-sticky-scroll-container'], stickyBackground],
        ['output-sticky', ['part panel', 'content', 'pane-body output-view', 'monaco-editor', 'sticky-widget'], stickyBackground],
        ['modal-editor', ['monaco-modal-editor-block', 'part editor modal-editor-part'], floatingSurface],
        ['editor-canvas', ['part editor', 'monaco-editor', 'monaco-editor-background'], 'rgba(0, 0, 0, 0)'],
      ];
      const color = (element) => {
        const style = getComputedStyle(element);
        return {background: style.backgroundColor, editor: style.getPropertyValue('--vscode-editor-background'), panel: style.getPropertyValue('--vscode-panel-background')};
      };
      const samples = [];
      try {
        workbench.appendChild(host);
        for (const [name, classes, expected] of fixtures) {
          host.replaceChildren();
          let element = host;
          for (const className of classes) {
            const child = document.createElement('div');
            child.className = className;
            element.appendChild(child);
            element = child;
          }
          samples.push({name, expected, ...color(element)});
        }
        const onboarding = document.querySelector('.onboarding-a-card');
        if (onboarding) samples.push({name: 'onboarding', expected: floatingSurface, ...color(onboarding)});
        const overlay = document.querySelector('.onboarding-a-overlay');
        const backdrop = overlay ? {background: getComputedStyle(overlay).backgroundColor, blur: getComputedStyle(overlay).backdropFilter} : null;
        return {title: document.title, samples, backdrop};
      } finally { host.remove(); }
    });
    await fs.writeFile(path.join(values.output, 'surfaces.json'), JSON.stringify(result, null, 2) + '\n');
    const screenshot = await page.screenshot({path: path.join(values.output, 'workbench.png')});
    if (values['check-sidebar-border']) {
      const delta = await page.evaluate(sidebarBorderVariation, screenshot.toString('base64'));
      assert.ok(delta <= 2, `Top border changes by ${delta} channel levels at the sidebar join`);
    }
    if (values['require-onboarding']) await page.locator('.onboarding-a-card').screenshot({path: path.join(values.output, 'onboarding.png')});
    console.table(result.samples.map(({name, background, expected}) => ({name, background, expected})));
    const failures = result.samples.filter(({background, expected}) => background !== expected);
    assert.deepEqual(failures, [], 'Floating surfaces must cover content; editor canvases must stay transparent');
    if (values['require-onboarding']) {
      assert.equal(result.backdrop.background, 'rgba(0, 0, 0, 0.4)');
      assert.equal(result.backdrop.blur, 'blur(8px)');
    }
    if (values['check-tree-rows']) {
      const rows = await explorerRowColors(page);
      await fs.writeFile(path.join(values.output, 'tree-rows.json'), JSON.stringify(rows, null, 2) + '\n');
      assert.deepEqual(rows.filter(({actual, expected}) => actual !== expected), [], 'Explorer tree row styles');
    }
  } finally { await browser.close(); }
}

main().catch((error) => {console.error(error); process.exitCode = 1;});
