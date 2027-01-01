'use strict';

// A color field is scoped to the Iris theme. Dots in setting and color names are literal.
function settingPath(key) {
  return key.startsWith('color:') ?
    ['workbench.colorCustomizations', '[Iris Nocturne]', key.slice(6)] : [key];
}

function rootSetting(key) {
  return settingPath(key)[0];
}

// Index object properties for local text edits. JSON.parse validates JSONC
// after comments/trailing commas are masked; offsets still refer to the source.
function indexObject(text) {
  const code = text.replace(/^\uFEFF/, ' ').replace(/"(?:\\.|[^"\\])*"|\/\*[\s\S]*?\*\/|\/\/[^\r\n]*/g,
      (token) => token.startsWith('/') ? token.replace(/[^\r\n]/g, ' ') : token);
  const data = JSON.parse(code.replace(/"(?:\\.|[^"\\])*"|,(?=\s*[}\]])/g,
      (token) => token === ',' ? ' ' : token));
  if (!data || Array.isArray(data) || typeof data !== 'object') throw new Error('User settings must be a JSON object.');
  const tokens = [...code.matchAll(/"(?:\\.|[^"\\])*"|[{}\[\],:]|[^\s{}\[\],:]+/g)];
  const properties = [];
  for (let i = 1; i < tokens.length - 1;) {
    const start = tokens[i].index;
    const key = JSON.parse(tokens[i][0]);
    const from = tokens[i + 2].index;
    let depth = 0;
    let j = i + 2;
    for (; j < tokens.length; j++) {
      const token = tokens[j][0];
      if (!depth && (token === ',' || token === '}')) break;
      if (token === '{' || token === '[') depth++;
      if (token === '}' || token === ']') depth--;
    }
    const last = tokens[j - 1];
    properties.push({key, start, from, to: last.index + last[0].length,
      comma: tokens[j][0] === ',' ? tokens[j].index : undefined});
    i = j + 1;
  }
  if (new Set(properties.map((property) => property.key)).size !== properties.length) {
    throw new Error('Resolve duplicate keys in User settings before managing the background.');
  }
  return {data, properties, opening: tokens[0].index};
}

function indentAt(text, offset) {
  return text.slice(0, offset).split('\n').at(-1).match(/^\s*/)[0];
}

function editObject(text, keys, value, fallbackIndent, newline, object = indexObject(text)) {
  const {data, properties, opening} = object;
  const [key, ...rest] = keys;
  const index = properties.findIndex((property) => property.key === key);
  const property = properties[index];
  if (rest.length) {
    if (!property && value === undefined) return text;
    if (!property) {
      for (const name of rest.reverse()) value = {[name]: value};
    } else {
      if (!data[key] || Array.isArray(data[key]) || typeof data[key] !== 'object') {
        throw new Error(`User setting ${key} must be a JSON object.`);
      }
      const original = text.slice(property.from, property.to);
      const updated = editObject(original, rest, value, indentAt(text, property.start) + '  ', newline);
      // Preserve empty objects that still contain user comments.
      if (indexObject(updated).properties.length || /\/\*|\/\//.test(updated)) {
        return text.slice(0, property.from) + updated + text.slice(property.to);
      }
      value = undefined;
    }
  }
  if (property && value === undefined) {
    const comma = property.comma ?? properties[index - 1]?.comma;
    const removed = text.slice(property.start, property.to);
    const comments = removed.replace(/"(?:\\.|[^"\\])*"|\/\*[\s\S]*?\*\/|\/\/[^\r\n]*|[^\s]/g,
        (token) => token.startsWith('/') ? token : '');
    // Remove a generated color's whole line only when it owns that line.
    const line = text.lastIndexOf('\n', property.start) + 1;
    if (line && property.comma === property.to && !comments.trim() &&
        !text.slice(line, property.start).trim() && text.startsWith(newline, property.comma + 1)) {
      return text.slice(0, line) + text.slice(property.comma + 1 + newline.length);
    }
    const edits = [{from: property.start, to: property.to, replacement: comments}];
    if (comma !== undefined) edits.push({from: comma, to: comma + 1});
    for (const {from, to, replacement = ''} of edits.sort((a, b) => b.from - a.from)) {
      text = text.slice(0, from) + replacement + text.slice(to);
    }
  } else if (property) {
    const indent = indentAt(text, property.start);
    text = text.slice(0, property.from) + JSON.stringify(value, null, 2).replace(/\n/g, newline + indent) + text.slice(property.to);
  } else if (value !== undefined) {
    const indent = properties.length ? indentAt(text, properties[0].start) : fallbackIndent;
    const tail = text.slice(opening + 1);
    text = text.slice(0, opening + 1) +
      `${newline}${indent}${JSON.stringify(key)}: ${JSON.stringify(value, null, 2).replace(/\n/g, newline + indent)}${properties.length ? ',' : ''}` +
      (tail.startsWith(newline) ? tail : newline + tail);
  }
  return text;
}

// Read fields from one settings snapshot. Each edit returns a new JSONC string.
function parseSettings(text) {
  const index = indexObject(text);
  return {
    get(key) {
      let value = index.data;
      for (const part of settingPath(key)) value = value?.[part];
      return value;
    },
    edit(key, value) {
      const newline = text.includes('\r\n') ? '\r\n' : '\n';
      return editObject(text, settingPath(key), value, '  ', newline, index);
    },
  };
}

module.exports = {parseSettings, rootSetting};
