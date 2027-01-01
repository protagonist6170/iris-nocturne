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
  'check-pickers': {type: 'boolean', default: false},
}});

// Quick Open and the Command Palette reuse the same widget, even mid-query.
async function checkPickers(page) {
  const widget = page.locator('.quick-input-widget:visible');
  const input = widget.locator('.quick-input-box input');
  const check = async (name, prefix) => {
    await input.waitFor({timeout: 5000});
    const sample = await input.evaluate(field => {
      const style = getComputedStyle(field.closest('.quick-input-widget'));
      return {value: field.value, fill: style.backgroundColor, image: style.backgroundImage,
        input: getComputedStyle(field.closest('.monaco-inputbox')).backgroundColor};
    });
    console.log(name, sample);
    assert.equal(sample.value, prefix, name);
    assert.equal(sample.fill, 'rgb(53, 43, 101)', name);
    assert.equal(sample.image, 'none', name);
    assert.equal(sample.input, 'rgba(0, 0, 0, 0)', name);
  };
  await page.keyboard.press('Meta+p');
  try {
    await check('Quick Open', '');
    await input.press('Shift+Period');
    await check('Command Palette', '>');
    await input.fill('>iris-no-such-command-93725');
    await check('Empty command results', '>iris-no-such-command-93725');
    await input.fill('>');
    await input.press('Backspace');
    await check('Return to files', '');
    await input.press('Shift+Digit2');
    await check('Go to Symbol', '@');
    await input.press('Escape');
    await page.keyboard.press('Meta+Shift+p');
    await check('Command Palette shortcut', '>');
  } finally {
    await page.keyboard.press('Escape');
  }
}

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
  await sample('hover', row, '#A8A2EC10');
  await row.click();
  await tree.focus();
  await page.mouse.move(0, 0);
  await sample('active selection', row, '#9DA9FF30');
  await row.hover();
  await sample('hover on active selection', row, '#9DA9FF30');
  await tree.evaluate(element => element.blur());
  assert.equal(await row.getAttribute('aria-selected'), 'true', 'The row must stay selected after blur');
  await sample('hover on inactive selection', row, '#9DA9FF20');
  await page.mouse.move(0, 0);
  await sample('inactive selection', row, '#9DA9FF20');

  await tree.press('ArrowDown');
  const focused = tree.locator('[role="treeitem"].focused');
  assert.equal(await focused.getAttribute('aria-selected'), 'false', 'ArrowDown must focus an unselected row');
  await sample('keyboard focus', focused, '#C6A9FF24');
  await sample('keyboard focus outline color', focused, '#C6A9FF', 'outlineColor');
  await sample('keyboard focus outline style', focused, 'solid', 'outlineStyle');
  await sample('keyboard focus outline width', focused, '1px', 'outlineWidth');

  // Apply VS Code's drop markers to the selected row without moving a file.
  const drops = await row.evaluate(element => {
    const rows = element.closest('.monaco-list-rows');
    const list = element.closest('[role="tree"]');
    const layers = () => [list, rows, element].map(node => getComputedStyle(node).backgroundColor)
      .filter(color => color !== 'rgba(0, 0, 0, 0)');
    const reference = document.createElement('span').style;
    reference.color = '#C6A9FF40';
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
    if (values['check-pickers']) await checkPickers(page);
    if (values['require-onboarding']) await page.locator('.onboarding-a-card').waitFor();
    const result = await page.evaluate(async () => {
      const workbench = document.querySelector('.monaco-workbench');
      const host = document.createElement('div');
      host.dataset.irisSurfaceProbe = '';
      host.style.cssText = 'position:fixed;left:-10000px;top:0;width:500px;pointer-events:none';
      // These inert fixtures exercise VS Code's installed CSS in the real
      // workbench cascade without signing in or starting microphone capture.
      // Read the reference color outside the probe fixtures.
      const native = getComputedStyle(workbench);
      if (native.backgroundImage === 'none') throw new Error('Enable the Iris gradient before checking popups');
      const source = native.backgroundImage.match(/^url\("(.+)"\)$/)?.[1];
      const local = new URL('./iris-nocturne-dark.png', document.baseURI);
      if (!source?.startsWith(local.href + '?v=')) throw new Error('Expected the local Iris PNG');
      const image = new Image();
      image.src = source;
      await image.decode();
      const nativeColor = (variable) => {
        const style = document.createElement('span').style;
        style.color = native.getPropertyValue(variable).trim();
        if (!style.color.startsWith('rgb(')) throw new Error(`Expected an opaque native color for ${variable}`);
        return style.color;
      };
      const floatingSurface = nativeColor('--vscode-welcomePage-tileBackground');
      const popup = nativeColor('--vscode-editorWidget-background');
      const popupSelection = nativeColor('--vscode-quickInputList-focusBackground');
      const popupBorder = nativeColor('--vscode-editorWidget-border');
      if (popup !== 'rgb(53, 43, 101)' || popupSelection !== 'rgb(81, 65, 131)' ||
          popupBorder !== 'rgb(121, 105, 172)') {
        throw new Error('Expected the Iris fixed popup palette');
      }
      if (nativeColor('--vscode-input-background') !== 'rgb(39, 31, 80)' ||
          nativeColor('--vscode-focusBorder') !== 'rgb(198, 169, 255)') {
        throw new Error('Expected shared violet inputs and focus outlines');
      }
      const clear = 'rgba(0, 0, 0, 0)';
      const selected = 'rgba(157, 169, 255, 0.19)';
      // Panels fit the unmodified window image to their own bounds.
      const editorPinned = nativeColor('--vscode-editorStickyScroll-background');
      const treePinned = nativeColor('--vscode-sideBarStickyScroll-background');
      const lineTint = 'rgba(157, 169, 255, 0.11)';
      const inactive = 'rgba(157, 169, 255, 0.125)';
      const fixtures = [
        ['dictation', ['part editor', 'monaco-editor', 'editor-dictation-widget'], popup],
        ['inline-chat', ['part editor', 'monaco-editor', 'inline-chat-content-widget'], popup],
        ['inline-chat-panel', ['part editor', 'monaco-editor', 'inline-chat'], popup],
        ['terminal-voice', ['part panel', 'terminal', 'terminal-voice'], popup],
        ['action-list', ['action-widget'], popup],
        ['browser-pause-message', ['part editor', 'browser-root', 'browser-overlay-paused-message'], popup],
        ['diff-canvas', ['part editor', 'monaco-component multiDiffEditor multiDiffEditor-standard'], clear],
        ['diff-header', ['part editor', 'monaco-component multiDiffEditor multiDiffEditor-standard', 'multiDiffEntry', 'header'], lineTint],
        ['diff-header-content', ['part editor', 'monaco-component multiDiffEditor multiDiffEditor-standard', 'multiDiffEntry', 'header', 'header-content'], clear],
        ['modal-editor', ['monaco-modal-editor-block', 'part editor modal-editor-part'], floatingSurface, 'panel'],
        ['onboarding-card', ['onboarding-a-card'], floatingSurface, 'panel'],
        ['accessible-view', ['accessible-view'], floatingSurface, 'panel'],
        ['peek', ['part editor', 'monaco-editor', 'peekview-widget'], popup],
        ['peek-title', ['part editor', 'peekview-widget', 'head'], clear],
        ['settings-hover', ['part editor', 'editor-instance', 'settings-editor', 'monaco-hover'], popup],
        ['onboarding-menu', ['onboarding-a-card', 'monaco-menu-container'], popup],
        ['accessible-hover', ['accessible-view', 'monaco-hover'], popup],
        ['modal-peek', ['part editor modal-editor-part', 'monaco-editor', 'peekview-widget'], popup],
        ['quick-input', ['quick-input-widget'], popup],
        ['suggestions', ['part editor', 'monaco-editor', 'editor-widget suggest-widget'], popup],
        ['suggestion-details', ['part editor', 'monaco-editor', 'suggest-details-container', 'suggest-details'], popup],
        ['workbench-details', ['workbench-suggest-widget', 'suggest-details'], popup],
        ['quick-fix', ['part editor', 'monaco-editor', 'context-view', 'action-widget action-widget-animated'], popup],
        ['workbench-suggestions', ['workbench-suggest-widget'], popup],
        ['modal-suggestions', ['part editor modal-editor-part', 'monaco-editor', 'suggest-widget'], popup],
        ['peek-hover', ['part editor', 'peekview-widget', 'monaco-editor', 'monaco-resizable-hover'], popup],
        ['modal-hover', ['part editor modal-editor-part', 'monaco-editor', 'monaco-resizable-hover'], popup],
        ['menu', ['monaco-menu-container'], popup],
        ['dropdown', ['monaco-select-box-dropdown-container'], popup],
        ['sidebar-tooltip', ['part sidebar', 'monaco-hover workbench-hover'], popup],
        ['aux-menu', ['part auxiliarybar', 'monaco-menu-container'], popup],
        ['panel-hover', ['part panel', 'monaco-hover workbench-hover'], popup],
        ['comment', ['part editor', 'monaco-editor', 'comment-thread-floating-widget'], popup],
        ['feedback', ['agent-feedback-widget-item'], popup],
        ['color-picker', ['standalone-colorpicker'], popup],
        ['inline-hints', ['monaco-editor', 'inlineSuggestionsHints withBorder'], popup],
        ['dialog', ['monaco-dialog-modal-block', 'dialog-shadow', 'monaco-dialog-box'], popup],
        ['notification-center', ['notifications-center'], popup],
        ['notification-title', ['notifications-center', 'notifications-center-header'], clear],
        ['keybinding', ['defineKeybindingWidget'], popup],
        ['tree-filter', ['monaco-list', 'monaco-tree-type-filter'], popup],
        ['find-options', ['findOptionsWidget'], popup],
        ['simple-find', ['simple-find-part'], popup],
        ['replace', ['simple-fr-find-part-wrapper'], popup],
        ['toast', ['notifications-toasts', 'notification-toast notification-fade-in-done'], popup],
        ['toast-list', ['notification-toast', 'notifications-list-container'], clear],
        ['workbench-hover', ['workbench-hover-container', 'monaco-hover workbench-hover'], popup],
        ['editor-hover', ['part editor', 'monaco-editor', 'monaco-resizable-hover'], popup],
        ['hover-content', ['part editor', 'monaco-editor', 'monaco-resizable-hover', 'monaco-hover'], clear],
        ['rename', ['part editor', 'monaco-editor', 'monaco-editor rename-box'], popup],
        ['rename-input', ['part editor', 'monaco-editor rename-box', 'rename-input-with-button', 'rename-input'], clear],
        ['find', ['part editor', 'monaco-editor', 'editor-widget find-widget visible'], popup],
        ['debug-toolbar', ['debug-toolbar'], popup],
        ['parameters', ['part editor', 'monaco-editor', 'editor-widget parameter-hints-widget'], popup],
        ['token-inspection', ['part editor', 'monaco-editor', 'token-inspect-widget'], popup],
        ['editor-message', ['part editor', 'monaco-editor', 'monaco-editor-overlaymessage', 'message'], popup],
        ['callout', ['spotlight-callout'], popup],
        ['extension-notice', ['extensions-viewlet', 'header', 'notification-container view-notification'], 'rgb(54, 57, 96)'],
        ['active-rail-item', ['part activitybar', 'action-item checked', 'active-item-indicator'], selected],
        ['extension-selection', ['extensions-viewlet', 'extensions-list', 'monaco-list', 'monaco-list-row selected'], inactive],
        ['current-line', ['part editor', 'monaco-editor focused', 'view-overlays', 'current-line'], lineTint],
        ['current-gutter', ['part editor', 'monaco-editor', 'margin-view-overlays', 'current-line current-line-margin'], lineTint],
        ['unmarked-gutter', ['part editor', 'monaco-editor', 'margin-view-overlays', 'current-line'], clear],
        ['reference-read', ['part editor', 'monaco-editor', 'wordHighlight'], 'rgba(63, 88, 149, 0.4)'],
        ['reference-write', ['part editor', 'monaco-editor', 'wordHighlightStrong'], 'rgba(30, 113, 112, 0.4)'],
        ['quick-fix-current', ['part editor', 'monaco-editor', 'action-widget', 'monaco-list', 'monaco-list-row action focused'], popupSelection],
        ['breadcrumb-current', ['monaco-breadcrumbs-picker', 'monaco-list', 'monaco-list-row focused'], popupSelection],
        ['peek-current', ['part editor', 'peekview-widget', 'ref-tree', 'monaco-list', 'monaco-list-row focused'], popupSelection],
        ['notebook-markdown', ['notebookOverlay', 'monaco-list', 'monaco-list-row markdown-cell-row selected focused'], selected],
        ['notebook-code', ['notebookOverlay', 'monaco-list', 'monaco-list-row code-cell-row selected focused', 'cell-focus-indicator cell-focus-indicator-left'], selected],
        ['editor-canvas', ['part editor', 'monaco-editor', 'monaco-editor-background'], clear],
      ];
      const chat = ['part auxiliarybar', 'chat-viewpane', 'interactive-session', 'interactive-input-part',
        'chat-input-container'];
      const input = nativeColor('--vscode-input-background');
      fixtures.push(['chat-input', chat, input],
        ['chat-input-editor', [...chat, 'chat-editor-container', 'interactive-input-editor',
          'monaco-editor', 'monaco-editor-background'], input]);
      const modernTabs = workbench.classList.contains('modern-ui-tabs');
      const tabStrip = ['title tabs', 'tabs-and-actions-container part-grid-top-strip',
        'monaco-scrollable-element'];
      const group = ['part editor', 'content', 'editor-group-container active'];
      for (const [name, state, expected] of [
        ['inactive', '', clear], ['active', 'active', selected], ['selected', 'selected', selected],
        ['unfocused-active', 'active', 'rgba(157, 169, 255, 0.094)'], ['unfocused-inactive', '', clear],
      ]) {
        const parent = name.startsWith('unfocused') ? ['part editor', 'content', 'editor-group-container'] : group;
        const tab = [...parent, ...tabStrip, 'tabs-container', ('tab ' + state).trim()];
        if (modernTabs) tab.push('tab-fill');
        fixtures.push([name + '-tab', tab, expected]);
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
        // The header must cover code without resizing the diff.
        const diff = fixture('part editor', 'monaco-component multiDiffEditor multiDiffEditor-compact multiDiffEditor-card',
          'multiDiffEntry', 'editorParent', 'editorContainer', 'monaco-diff-editor');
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
        function assertSolid(node, expected) {
          const style = getComputedStyle(node);
          if (style.backgroundColor !== expected || style.backgroundImage !== 'none' ||
              getComputedStyle(node, '::before').backgroundImage !== 'none') {
            throw new Error(`${node.className} expected solid ${expected}, got ${style.background}`);
          }
        }
        const pinnedHeader = getComputedStyle(header);
        if (pinnedHeader.backgroundColor !== editorPinned ||
            pinnedHeader.backgroundImage !== `linear-gradient(${lineTint}, ${lineTint})`) {
          throw new Error(`Translated header must cover the diff, got ${pinnedHeader.background}`);
        }
        if (['top', 'left', 'width', 'height'].some(key => after[key] !== before[key])) {
          throw new Error('Pinned file headers must not move or resize code');
        }
        const columns = [
          ['sticky-widget-line-numbers', 'sticky-line-number'],
          ['sticky-widget-lines-scrollable', 'sticky-widget-lines', 'sticky-line-content'],
        ];
        // Only the large panels own a local canvas.
        const modal = ['monaco-modal-editor-block', 'part editor modal-editor-part'];
        const settings = fixture('part editor', 'editor-instance', 'settings-editor').parentElement;
        const settingsStyle = getComputedStyle(settings);
        if (settingsStyle.backgroundImage !== native.backgroundImage || settingsStyle.backgroundSize !== '100% 100%') {
          throw new Error('Settings must fit the untinted window image to its own bounds');
        }
        // The preview and results share the opaque background of the Peek widget.
        for (const parent of [['part editor'], modal]) {
          for (const path of [['preview', 'monaco-editor', 'monaco-editor-background'],
                              ['preview', 'monaco-editor', 'margin'], ['ref-tree', 'monaco-list-rows']]) {
            const child = fixture(...parent, 'peekview-widget', 'body', ...path);
            const peek = child.closest('.peekview-widget');
            for (let node = child; node !== peek; node = node.parentElement) {
              const style = getComputedStyle(node);
              if (style.backgroundImage !== 'none' || style.backgroundColor !== clear) {
                throw new Error(`Unexpected background on Peek ${node.className}: ${style.background}`);
              }
            }
          }
        }
        const regionImage = (name) => {
          const style = document.createElement('span').style;
          style.backgroundImage = native.getPropertyValue('--iris-' + name);
          if (!style.backgroundImage) throw new Error(`Missing Iris ${name} gradient`);
          return style.backgroundImage;
        };
        const terminalTint = 'rgba(157, 169, 255, 0.063)';
        const terminalOverlay = `linear-gradient(${terminalTint}, ${terminalTint})`;
        function checkPane(node, fill, overlay) {
          const part = node.closest('.part');
          const style = getComputedStyle(node);
          const image = part.classList.contains('editor') ? native.backgroundImage :
            regionImage(part.classList.contains('panel') ? 'panel' : 'sidebar');
          const expected = overlay ? `${overlay}, ${image}` : image;
          if (style.backgroundColor !== fill || style.backgroundImage !== expected ||
              style.backgroundAttachment.split(', ').at(-1) !== 'fixed' ||
              style.backgroundPosition.split(', ').at(-1) !== '0px 0px' ||
              style.backgroundSize.split(', ').at(-1) !== `100% ${window.innerHeight}px`) {
            throw new Error(`${node.className} backing does not match ${part.className}: ${style.background}`);
          }
        }
        function checkPinned(prefix, expected, mode = 'gradient') {
          for (const column of columns) {
            const widgetClass = mode === 'peek' ? 'sticky-widget peek' : 'sticky-widget';
            const line = fixture(...prefix, 'monaco-editor', widgetClass, ...column);
            const widget = line.closest('.sticky-widget');
            for (let node = line; node !== widget.parentElement; node = node.parentElement) {
              if (mode === 'gradient') checkPane(node, expected);
              else assertSolid(node, expected);
            }
            const border = document.createElement('span').style;
            border.color = '#C9A1FE52';
            if (getComputedStyle(widget).borderBottomColor !== border.color) {
              throw new Error('Pinned code must use the soft iris separator');
            }
            if (mode === 'gradient') continue;
            const tint = document.createElement('span').style;
            tint.color = getComputedStyle(widget).getPropertyValue('--vscode-editorStickyScrollHover-background');
            if (!tint.color.startsWith('rgb(') || tint.color === expected) {
              throw new Error('Pinned line hover must stay opaque and visible');
            }
          }
        }
        for (const parent of [['part editor'], modal]) {
          checkPinned(parent, editorPinned, parent === modal ? 'modal' : 'gradient');
          checkPinned([...parent, 'peekview-widget'], popup, 'peek');
          const notebook = fixture(...parent, 'notebookOverlay', 'notebook-sticky-scroll-container');
          if (parent === modal) assertSolid(notebook, editorPinned);
          else checkPane(notebook, editorPinned);
          const rule = document.createElement('span').style;
          rule.color = '#A7A1CF3B';
          if (getComputedStyle(notebook).boxShadow !== `${rule.color} 0px -1px 0px 0px inset`) {
            throw new Error('Notebook headings need a thin separator without changing height');
          }
          checkPane(fixture(...parent, 'terminal-sticky-scroll'), floatingSurface, terminalOverlay);
        }
        // xterm draws its own canvas before VS Code adds the hover overlay.
        for (const role of ['terminalStickyScroll', 'terminalStickyScrollHover']) {
          const style = document.createElement('span').style;
          style.color = native.getPropertyValue(`--vscode-${role}-background`);
          if (style.color !== clear) throw new Error(`${role} must leave the terminal canvas transparent`);
        }
        const chrome = regionImage('chrome-gradient');
        const sidebar = regionImage('sidebar');
        // Modern UI may add its own noTabsBackground image over this fill.
        const hiddenTabs = getComputedStyle(fixture(...group, 'title'));
        if (hiddenTabs.backgroundColor !== nativeColor('--vscode-editorGroupHeader-tabsBackground') ||
            hiddenTabs.backgroundImage === chrome) {
          throw new Error('Hidden tabs must retain their original title background');
        }
        const tabs = fixture(...group, ...tabStrip, 'tabs-container');
        const strip = tabs.closest('.tabs-and-actions-container');
        assertSolid(tabs, clear);
        assertSolid(strip.parentElement, clear);
        if (getComputedStyle(strip).backgroundImage !== chrome || getComputedStyle(strip).backgroundColor !== clear) {
          throw new Error('Multiple tabs must share a single translucent title gradient');
        }
        if (modernTabs) {
          checkPane(fixture(...group, ...tabStrip, 'sticky-tabs-background'), editorPinned, chrome);
        } else {
          const pinned = fixture(...group, ...tabStrip, 'tabs-container', 'tab sizing-fit sticky sticky-shrink');
          checkPane(pinned, editorPinned, `linear-gradient(${clear}, ${clear}), ${chrome}`);
          pinned.parentElement.classList.add('disable-sticky-tabs');
          assertSolid(pinned, clear);
        }
        const ruler = fixture('part editor', 'monaco-editor', 'view-ruler');
        const rulerStyle = document.createElement('span').style;
        rulerStyle.color = '#B1B6D02E';
        if (!getComputedStyle(ruler).boxShadow.includes(rulerStyle.color)) {
          throw new Error('Default ruler must tint the local editor gradient');
        }
        ruler.style.boxShadow = 'inset 1px 0 #7EDBD0';
        if (!getComputedStyle(ruler).boxShadow.includes('rgb(126, 219, 208)')) {
          throw new Error('Explicit ruler colors must take precedence');
        }
        const composer = fixture(...chat);
        for (const [focused, role] of [[false, 'input-border'], [true, 'focusBorder']]) {
          composer.classList.toggle('focused', focused);
          if (getComputedStyle(composer).borderTopColor !== nativeColor('--vscode-' + role)) {
            throw new Error(`Chat input must keep the native ${role}`);
          }
        }
        for (const region of ['sidebar', 'auxiliarybar', 'panel', 'editor']) {
          if (region !== 'editor') {
            const part = 'part ' + region;
            const fill = region === 'panel' ? nativeColor('--vscode-panelStickyScroll-background') : treePinned;
            checkPinned([part, 'content', 'pane-body output-view'], fill);
            checkPane(fixture(part, 'terminal-sticky-scroll'), fill, terminalOverlay);
            const tree = fixture(part, 'monaco-list', 'monaco-scrollable-element');
            const append = (parent, className) => {
              const node = document.createElement('div');
              node.className = className;
              parent.appendChild(node);
              return node;
            };
            append(append(append(tree, 'monaco-list-rows'), 'monaco-list-row'), 'monaco-tl-row');
            const row = append(append(tree, 'monaco-tree-sticky-container'), 'monaco-list-row monaco-tree-sticky-row');
            append(row, 'monaco-tl-row');
            checkPane(row.parentElement, fill);
            checkPane(row, fill);
            row.classList.add('selected');
            checkPane(row, fill);
            const actual = getComputedStyle(row.firstElementChild).backgroundColor;
            if (actual !== inactive) {
              throw new Error(`${region} pinned tint ${actual} expected ${inactive}`);
            }
          }
          const element = region === 'editor'
            ? fixture('part editor', 'editor-group-container', 'title', 'single-tab title-label').parentElement
            : fixture(`part ${region}`, 'title');
          const title = getComputedStyle(element);
          if (title.backgroundImage !== chrome || title.backgroundColor !== clear) {
            throw new Error(`${region} title must show the translucent Iris gradient`);
          }
          if (region === 'sidebar' || region === 'auxiliarybar') {
            const base = getComputedStyle(element.parentElement);
            if (!base.backgroundImage.startsWith(sidebar)) {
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
        for (const name of ['workbench-hover-pointer', 'spotlight-callout-pointer']) {
          const pointer = getComputedStyle(fixture(name), '::after');
          if (pointer.backgroundColor !== popup || pointer.borderRightColor !== popupBorder ||
              pointer.borderBottomColor !== popupBorder || pointer.backgroundImage !== 'none' ||
              pointer.backdropFilter !== 'none') {
            throw new Error(`${name} must match the popup fill and border`);
          }
        }
        for (const path of [
          ['part editor', 'monaco-editor', 'monaco-resizable-hover', 'monaco-hover'],
          ['part editor', 'monaco-editor', 'suggest-details'],
          ['part editor', 'monaco-editor', 'parameter-hints-widget', 'docs'],
          ['part sidebar', 'monaco-hover workbench-hover'],
        ]) {
          const code = document.createElement('code');
          fixture(...path).appendChild(code);
          if (getComputedStyle(code).backgroundColor !== 'rgba(157, 169, 255, 0.14)') {
            throw new Error(`Inline code tint missing in ${path.join(' > ')}`);
          }
        }
        const bordered = new Set(['action-list', 'editor-hover', 'workbench-hover',
          'suggestions', 'suggestion-details', 'find', 'parameters', 'callout',
          'inline-chat', 'inline-chat-panel', 'comment']);
        for (const [name, classes, expected, variant = expected === popup ? 'popup' : undefined] of fixtures) {
          const element = fixture(...classes);
          const sample = {name, expected, ...color(element)};
          if (bordered.has(name)) {
            // Frosted Glass draws the callout and comment borders on pseudo-elements.
            const border = getComputedStyle(element);
            const pseudo = name === 'callout' ? '::after' : name === 'comment' ? '::before' : null;
            const painted = pseudo && border.borderTopColor === clear
              ? getComputedStyle(element, pseudo) : border;
            if (painted.borderTopColor !== popupBorder || painted.borderTopWidth === '0px') {
              throw new Error(`${name} has unexpected border ${painted.borderTop}`);
            }
          }
          if (element.classList.contains('tab-fill')) {
            samples.push({name: name + '-backing', expected: clear, ...color(element.parentElement)});
          }
          if (variant) {
            const style = getComputedStyle(element);
            sample.variant = variant;
            sample.matchesImage = style.backgroundImage === (variant === 'panel' ? native.backgroundImage : 'none');
            const glass = getComputedStyle(element, '::before');
            sample.covered = glass.content !== 'none' &&
              (glass.backgroundColor !== clear || glass.backgroundImage !== 'none' || glass.backdropFilter !== 'none');
            sample.size = style.backgroundSize;
          } else if (expected === clear || expected === lineTint) {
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
      assert.equal(sample.hasImage, false, `${sample.name} must not draw an image`);
    }
    for (const sample of result.samples.filter((entry) => entry.variant)) {
      assert.equal(sample.matchesImage, true, `${sample.name} must use the ${sample.variant} background`);
      assert.equal(sample.covered, false, `${sample.name} must not have a glass overlay`);
      if (sample.variant !== 'panel') continue;
      assert.equal(sample.size, '100% 100%', `${sample.name} must span its own bounds`);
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
