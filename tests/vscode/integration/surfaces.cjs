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
  const frame = ctx.getImageData(0, 0, 1, 1).data;
  let maxDelta = 0;
  for (let y = 0; y < canvas.height; y++) {
    const {data} = ctx.getImageData(0, y, canvas.width, 1);
    for (let i = 4; i < data.length; i++) {
      maxDelta = Math.max(maxDelta, Math.abs(data[i] - data[i % 4]));
    }
  }
  if (sidebar.closest('.modern-ui.modern-ui-connected-editor-tabs:not(.modern-ui-compact, .agent-sessions-workbench)')) {
    // Sample actual paint, including the seam shared by two independently clipped parts.
    const sample = (x, y) => {
      ctx.drawImage(image, -Math.floor(x * scale), -Math.floor(y * scale));
      return ctx.getImageData(0, 0, 1, 1).data;
    };
    const checkPixel = (name, x, y, expected = frame) => {
      const pixel = sample(x, y);
      if (pixel.some((channel, i) => Math.abs(channel - expected[i]) > 2)) {
        throw new Error(`${name} at (${x}, ${y}): ${pixel} vs ${expected}`);
      }
    };
    const inward = left ? 1 : -1;
    const x = join + inward * stroke / 2;
    checkPixel('Activity Bar divider', x, b.top + b.height / 2);
    const title = sidebar.querySelector(':scope > .title:not(.has-composite-bar)');
    if (title?.clientHeight) {
      const r = title.getBoundingClientRect();
      checkPixel('Sidebar title join', x, r.bottom - stroke / 2);
      checkPixel('Sidebar title rule', r.left + r.width / 2, r.bottom - stroke / 2);
      // A square junction leaves the title gradient visible just inside the corner.
      const y = r.bottom - 2.25;
      checkPixel('Sidebar inner corner', join + inward * 2.25, y, sample(join + inward * 8, y));
    }
    const singles = document.querySelectorAll('.part.editor:not(.modal-editor-part) .editor-group-container > .title:has(.single-tab.title-label)');
    for (const single of singles) {
      if (!single.clientHeight) continue;
      const r = single.getBoundingClientRect();
      const group = single.parentElement;
      if (!single.matches('.compact-height, .tabs')) {
        if (r.height !== 32 || (title?.clientHeight && r.height !== title.clientHeight)) {
          throw new Error(`Expected 32px sidebar and single editor titles, got ${title?.clientHeight} and ${r.height}`);
        }
        const editor = group.querySelector(':scope > .editor-container');
        if (editor?.clientHeight && editor.getBoundingClientRect().top - r.top !== 35) {
          throw new Error('The single editor title must preserve the 35px content offset');
        }
      }
      if (group.classList.contains('active')) {
        checkPixel('Single editor title rule', r.left + r.width / 2, r.bottom - stroke / 2);
      }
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
      // Read the reference color outside the probe fixtures.
      const native = getComputedStyle(workbench);
      const nativeColor = (variable) => {
        const style = document.createElement('span').style;
        style.color = native.getPropertyValue(variable).trim();
        if (!style.color.startsWith('rgb(')) throw new Error(`Expected an opaque native color for ${variable}`);
        return style.color;
      };
      const floatingSurface = nativeColor('--vscode-welcomePage-tileBackground');
      const clear = 'rgba(0, 0, 0, 0)';
      const selected = 'rgba(157, 169, 255, 0.19)';
      // Let Chromium normalize the alpha values in the same way as the theme.
      const canvas = (veil) => {
        const style = document.createElement('span').style;
        const tint = 'linear-gradient(#C9A1FE2E, #9DA9FF2E)';
        const overlay = veil ? `linear-gradient(${veil}, ${veil}), ` : '';
        style.backgroundImage = overlay + tint + ', ' + native.backgroundImage;
        return style.backgroundImage;
      };
      const images = {editor: native.backgroundImage, panel: canvas(), list: canvas('#3D406347'), hint: canvas('#3D406380')};
      const fixtures = [
        ['dictation', ['part editor', 'monaco-editor', 'editor-dictation-widget'], floatingSurface, 'hint'],
        ['inline-chat', ['part editor', 'monaco-editor', 'inline-chat-content-widget'], floatingSurface, 'list'],
        ['terminal-voice', ['part panel', 'terminal', 'terminal-voice'], floatingSurface, 'hint'],
        ['action-list', ['action-widget'], floatingSurface, 'list'],
        ['browser-pause-message', ['part editor', 'browser-root', 'browser-overlay-paused-message'], floatingSurface, 'hint'],
        ['diff-canvas', ['part editor', 'monaco-component multiDiffEditor multiDiffEditor-standard'], clear],
        ['diff-header', ['part editor', 'monaco-component multiDiffEditor multiDiffEditor-standard', 'multiDiffEntry', 'header'], clear],
        ['diff-header-content', ['part editor', 'monaco-component multiDiffEditor multiDiffEditor-standard', 'multiDiffEntry', 'header', 'header-content'], clear],
        ['modal-editor', ['monaco-modal-editor-block', 'part editor modal-editor-part'], floatingSurface, 'panel'],
        ['onboarding-card', ['onboarding-a-card'], floatingSurface, 'panel'],
        ['peek', ['part editor', 'monaco-editor', 'peekview-widget'], floatingSurface, 'panel'],
        ['peek-results', ['part editor', 'peekview-widget', 'body', 'ref-tree', 'monaco-list-rows'], clear],
        ['quick-input', ['quick-input-widget'], floatingSurface, 'list'],
        ['suggestions', ['part editor', 'monaco-editor', 'editor-widget suggest-widget'], floatingSurface, 'editor'],
        ['suggestion-details', ['part editor', 'monaco-editor', 'suggest-details-container', 'suggest-details'], floatingSurface, 'editor'],
        ['quick-fix', ['part editor', 'monaco-editor', 'context-view', 'action-widget action-widget-animated'], floatingSurface, 'editor'],
        ['workbench-suggestions', ['workbench-suggest-widget'], floatingSurface, 'list'],
        ['modal-suggestions', ['part editor modal-editor-part', 'monaco-editor', 'suggest-widget'], floatingSurface, 'list'],
        ['peek-hover', ['part editor', 'peekview-widget', 'monaco-editor', 'monaco-resizable-hover'], floatingSurface, 'hint'],
        ['menu', ['monaco-menu-container'], floatingSurface, 'list'],
        ['dropdown', ['monaco-select-box-dropdown-container'], floatingSurface, 'list'],
        ['dialog', ['monaco-dialog-modal-block', 'dialog-shadow', 'monaco-dialog-box'], floatingSurface, 'list'],
        ['notification-center', ['notifications-center'], floatingSurface, 'list'],
        ['toast', ['notifications-toasts', 'notification-toast notification-fade-in-done'], floatingSurface, 'hint'],
        ['toast-list', ['notification-toast', 'notifications-list-container'], clear],
        ['hover', ['monaco-hover workbench-hover'], floatingSurface, 'hint'],
        ['editor-hover', ['part editor', 'monaco-editor', 'monaco-resizable-hover'], floatingSurface, 'editor'],
        ['hover-content', ['part editor', 'monaco-editor', 'monaco-resizable-hover', 'monaco-hover'], clear],
        ['rename', ['part editor', 'monaco-editor', 'monaco-editor rename-box'], floatingSurface, 'hint'],
        ['find', ['part editor', 'monaco-editor', 'editor-widget find-widget'], floatingSurface, 'hint'],
        ['parameters', ['part editor', 'monaco-editor', 'editor-widget parameter-hints-widget'], floatingSurface, 'editor'],
        ['extension-notice', ['extensions-viewlet', 'header', 'notification-container view-notification'], 'rgb(54, 57, 96)'],
        ['extension-selection', ['extensions-viewlet', 'extensions-list', 'monaco-list-row selected'], 'rgba(168, 162, 236, 0.11)'],
        ['quick-fix-current', ['part editor', 'monaco-editor', 'action-widget', 'monaco-list', 'monaco-list-row action focused'], selected],
        ['notebook-markdown', ['notebookOverlay', 'monaco-list', 'monaco-list-row markdown-cell-row selected focused'], selected],
        ['notebook-code', ['notebookOverlay', 'monaco-list', 'monaco-list-row code-cell-row selected focused', 'cell-focus-indicator cell-focus-indicator-left'], selected],
        ['editor-canvas', ['part editor', 'monaco-editor', 'monaco-editor-background'], clear],
      ];
      if (workbench.classList.contains('modern-ui-tabs')) {
        const tab = ['part editor', 'editor-group-container active', 'tab active selected', 'tab-fill'];
        fixtures.push(['active-tab-fill', tab, selected]);
      }
      const color = (element) => {
        const style = getComputedStyle(element);
        return {background: style.backgroundColor, editor: style.getPropertyValue('--vscode-editor-background'), panel: style.getPropertyValue('--vscode-panel-background')};
      };
      const samples = [];
      try {
        workbench.appendChild(host);
        const fixture = (...classes) => {
          host.replaceChildren();
          let element = host;
          for (const className of classes) {
            const child = document.createElement('div');
            child.className = className;
            element.appendChild(child);
            element = child;
          }
          return element;
        };
        // VS Code pins a file header by translating it over the diff.
        // Only the visible area should shrink. The code must stay in place.
        const diff = fixture('part editor', 'monaco-component multiDiffEditor multiDiffEditor-compact multiDiffEditor-card',
          'multiDiffEntry', 'editorParent', 'editorContainer', 'monaco-diff-editor');
        const viewport = diff.parentElement;
        const entry = diff.closest('.multiDiffEntry');
        entry.style.cssText = 'position:absolute;top:0;width:460px;height:260px';
        diff.style.cssText = 'position:relative;height:220px';
        const header = document.createElement('div');
        header.className = 'header';
        header.style.height = '36px';
        entry.prepend(header);
        const before = diff.getBoundingClientRect();
        header.classList.add('shadow');
        header.style.transform = 'translateY(80px)';
        const after = diff.getBoundingClientRect();
        if (viewport.getBoundingClientRect().top !== header.getBoundingClientRect().bottom ||
            getComputedStyle(viewport).overflowY !== 'clip' ||
            ['top', 'left', 'width', 'height'].some(key => after[key] !== before[key])) {
          throw new Error('Pinned file headers must clip the underlying diff without moving or resizing its code');
        }
        const columns = [
          ['sticky-widget-line-numbers', 'sticky-line-number'],
          ['sticky-widget-lines-scrollable', 'sticky-line-content'],
        ];
        // The nearest floating surface determines the gradient's size and origin.
        const modal = ['monaco-modal-editor-block', 'part editor modal-editor-part'];
        for (const surface of [modal, ['part editor', 'peekview-widget'], [...modal, 'peekview-widget']]) {
          const peek = surface.at(-1) === 'peekview-widget';
          for (const [column, row] of columns) {
            const line = fixture(...surface, 'monaco-editor', peek ? 'sticky-widget peek' : 'sticky-widget', column, row);
            const panel = line.closest('.modal-editor-part, .peekview-widget');
            panel.style.cssText = 'position:relative;left:37px;top:61px;width:480px;height:320px';
            const bounds = panel.getBoundingClientRect();
            const backing = getComputedStyle(line, '::before');
            if (backing.backgroundImage !== images.panel ||
                ['left', 'top', 'width', 'height'].some(key => parseFloat(backing[key]) !== bounds[key])) {
              throw new Error(`${row} must align its gradient with ${panel.className}`);
            }
          }
        }
        // xterm draws its own canvas before VS Code adds the hover overlay.
        for (const role of ['terminalStickyScroll', 'terminalStickyScrollHover']) {
          const style = document.createElement('span').style;
          style.color = native.getPropertyValue(`--vscode-${role}-background`);
          if (style.color !== clear) throw new Error(`${role} must leave the terminal canvas transparent`);
        }
        const chrome = document.createElement('span').style;
        chrome.backgroundImage = native.getPropertyValue('--iris-chrome-gradient');
        const sidebar = document.createElement('span').style;
        sidebar.backgroundImage = native.getPropertyValue('--iris-sidebar');
        if (!chrome.backgroundImage) throw new Error('Missing Iris title gradient');
        if (!sidebar.backgroundImage) throw new Error('Missing Iris sidebar gradient');
        for (const region of ['sidebar', 'auxiliarybar', 'panel', 'editor']) {
          const widget = ['monaco-editor', 'sticky-widget'];
          if (region !== 'editor') widget.unshift('content', 'pane-body output-view');
          const pinned = [['terminal-sticky-scroll'], widget, ...columns.map(c => [...widget, ...c])];
          if (region === 'editor') pinned.push(['notebookOverlay', 'notebook-sticky-scroll-container']);
          for (const classes of pinned) {
            const header = fixture(`part ${region}`, ...classes);
            const style = getComputedStyle(header);
            const base = region === 'editor' ? native : getComputedStyle(header.closest('.part'));
            if (style.backgroundImage === 'none' || !base.backgroundImage.startsWith(style.backgroundImage) ||
                style.backgroundAttachment !== 'fixed' || style.backgroundSize.split(' ')[1] !== `${innerHeight}px`) {
              throw new Error(`${region} ${classes.at(-1)} must follow its region's viewport gradient`);
            }
          }
          const element = region === 'editor'
            ? fixture('part editor', 'editor-group-container', 'title', 'single-tab title-label').parentElement
            : fixture(`part ${region}`, 'title');
          const title = getComputedStyle(element);
          if (title.backgroundImage !== chrome.backgroundImage || title.backgroundColor !== clear) {
            throw new Error(`${region} title must show the translucent Iris gradient`);
          }
          if (region === 'sidebar' || region === 'auxiliarybar') {
            const base = getComputedStyle(element.parentElement);
            if (!base.backgroundImage.startsWith(sidebar.backgroundImage)) {
              throw new Error(`${region} title must sit over the sidebar gradient`);
            }
          }
        }
        for (const kind of ['offline', 'error', 'warning']) {
          const icon = fixture('part statusbar', 'items-container', `statusbar-item ${kind}-kind`,
              'statusbar-item-label', 'codicon');
          const role = kind === 'warning' ? 'Warning' : 'Error';
          const foreground = getComputedStyle(icon).color;
          const text = getComputedStyle(icon.parentElement).color;
          if (foreground !== nativeColor(`--vscode-editor${role}-foreground`) ||
              text !== nativeColor('--vscode-foreground')) {
            throw new Error(`${kind} expected a ${role} icon and light text, got ${foreground} and ${text}`);
          }
        }
        for (const [name, classes, expected, variant] of fixtures) {
          const element = fixture(...classes);
          const sample = {name, expected, ...color(element)};
          if (element.classList.contains('tab-fill')) {
            samples.push({name: 'active-tab-backing', expected: clear, ...color(element.parentElement)});
          }
          if (variant) {
            const style = getComputedStyle(element);
            sample.variant = variant;
            sample.hasCanvas = native.backgroundImage !== 'none' && style.backgroundImage === images[variant];
            sample.size = style.backgroundSize;
            if (variant === 'editor') {
              const scales = element.getAnimations().some(({effect}) =>
                effect.getKeyframes().some((frame) => 'transform' in frame));
              sample.aligned = style.backgroundAttachment === 'fixed' && style.backgroundPosition === '50% 50%' &&
                style.backgroundSize === `${innerWidth}px ${innerHeight}px` && !scales;
            }
            const glass = getComputedStyle(element, '::before');
            sample.covered = glass.content !== 'none' && (glass.backgroundColor !== clear || glass.backdropFilter !== 'none');
          } else if (expected === clear) {
            sample.hasImage = getComputedStyle(element).backgroundImage !== 'none';
          }
          samples.push(sample);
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
    for (const sample of result.samples.filter((entry) => entry.hasImage !== undefined)) {
      assert.equal(sample.hasImage, false, `${sample.name} must reveal its parent canvas`);
    }
    for (const sample of result.samples.filter((entry) => entry.variant)) {
      assert.equal(sample.hasCanvas, true, `${sample.name} must use the ${sample.variant} gradient`);
      assert.equal(sample.covered, false, `${sample.name} must not have a glass overlay`);
      if (sample.variant === 'editor') {
        assert.equal(sample.aligned, true, `${sample.name} must follow the editor viewport`);
        continue;
      }
      for (const layer of sample.size.split(', ')) {
        assert.equal(layer, '100% 100%', `${sample.name} must span its own bounds`);
      }
    }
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
