'use strict';
const assert = require('node:assert/strict');
const {test} = require('node:test');
const {parseSettings} = require('../../ports/vscode/extension/settings-text');

test('replacing an escaped setting changes only its value', () => {
  const source = [
    '\uFEFF// profile',
    '{',
    '  "personal": {"url":"https://example.test/x,//y", "array":[1,{"quoted":"} ] ,"},],},',
    '  "window.\\u0074itleBarStyle" /* title */ : "native",',
    '}',
  ].join('\r\n');
  const settings = parseSettings(source);
  assert.equal(settings.get('window.titleBarStyle'), 'native');
  assert.equal(settings.edit('window.titleBarStyle', 'custom'), source.replace('"native"', '"custom"'));
});

test('inserting and removing a color preserves other themes and prunes empty objects', () => {
  const field = 'color:terminal.background';
  const otherTheme = '"[Other Theme]" : {"terminal.background":"#112233"}';
  for (const source of ['{\r\n}', '{\r\n  "workbench.colorCustomizations": {' + otherTheme + '}\r\n}']) {
    const updated = parseSettings(source).edit(field, '#00000000');
    assert.doesNotMatch(updated, /(?<!\r)\n/);
    const colors = JSON.parse(updated)['workbench.colorCustomizations'];
    assert.equal(colors['[Iris Nocturne]']['terminal.background'], '#00000000');
    const settings = parseSettings(updated);
    assert.equal(settings.get(field), '#00000000');
    const restored = settings.edit(field, undefined);
    assert.deepEqual(JSON.parse(restored), JSON.parse(source));
    if (source.includes(otherTheme)) assert.ok(restored.includes(otherTheme));
  }
});

test('adding and removing gradient defaults leaves no blank lines around personal colors', () => {
  const appearance = require('../../ports/vscode/extension/managed-appearance.json');
  const colors = appearance['workbench.colorCustomizations']['[Iris Nocturne]'];
  const source = [
    '{',
    '  "workbench.colorCustomizations": {',
    '    "[Iris Nocturne]": {',
    '      // keep this override',
    '      "editor.foreground": "#123456",',
    '    },',
    '  },',
    '}',
  ].join('\r\n');
  let text = source;
  for (const [key, color] of Object.entries(colors)) text = parseSettings(text).edit('color:' + key, color);
  assert.equal(text.split('\r\n').length, source.split('\r\n').length + Object.keys(colors).length);
  for (const key of Object.keys(colors)) text = parseSettings(text).edit('color:' + key, undefined);
  assert.equal(text, source);
});

test('removing the last color retains its comment and enclosing theme', () => {
  const source = [
    '{ "workbench.colorCustomizations": {',
    '  "[Iris Nocturne]": {',
    '    "editor.background" /* keep here */: "#123456",',
    '  },',
    '}, }',
  ].join('\n');
  const edited = parseSettings(source).edit('color:editor.background', undefined);
  assert.equal(edited, source.replace('"editor.background" /* keep here */: "#123456",', ' /* keep here */ '));
  assert.deepEqual(parseSettings(edited).get('workbench.colorCustomizations'), {'[Iris Nocturne]': {}});
});

test('ambiguous keys and malformed color containers are rejected', () => {
  assert.throws(() => parseSettings('{"a":1,"\\u0061":2}'), /duplicate keys/);
  assert.throws(() => parseSettings('[]'), /must be a JSON object/);
  const malformed = parseSettings('{"workbench.colorCustomizations":{"[Iris Nocturne]":[]}}');
  assert.throws(() => malformed.edit('color:editor.background', '#123456'), /must be a JSON object/);
});
