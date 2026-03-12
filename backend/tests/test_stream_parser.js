const assert = require('assert')

function parseChunk(data) {
  try {
    const parsed = JSON.parse(data);
    let content = '';
    if (parsed.content !== undefined && parsed.content !== null) content = parsed.content;
    else if (parsed.response !== undefined && parsed.response !== null) content = parsed.response;
    else if (parsed.textResponse !== undefined && parsed.textResponse !== null) content = parsed.textResponse;
    else if (parsed.token !== undefined && parsed.token !== null) content = parsed.token;
    else if (typeof parsed === 'string') content = parsed;
    return content;
  } catch {
    const rawContent = data.trim();
    if (rawContent && rawContent !== '[DONE]') return rawContent;
    return '';
  }
}

const cases = [
  ['{"content": "a"}', 'a'],
  ['{"textResponse": "b"}', 'b'],
  ['{"token": "c"}', 'c'],
  ['{"response": "d"}', 'd'],
  ['"raw"', 'raw'],
  ['[DONE]', ''],
  ['Just some raw SSE chunk without json', 'Just some raw SSE chunk without json']
]

cases.forEach(([inp, out]) => {
  assert.strictEqual(parseChunk(inp), out);
});

console.log("Client logic: All AI Base SSE chunks parsed correctly.");
