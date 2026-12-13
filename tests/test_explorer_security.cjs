const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(require('node:path').join(__dirname, '../public/app.js'), 'utf8');
const context = {
    window: { location: { pathname: '/' } },
    document: {
        querySelector: () => null, querySelectorAll: () => [], addEventListener() {},
        createElement: tag => ({ tag, setAttribute() {} }),
    }, URL,
};
vm.runInNewContext(source.replace(/\}\)\(\);\s*$/, 'globalThis.testApi = { documentLink, renderKnowledgeGraphChart, state, catalogQuery, matchesCatalog };\n})();'), context);
for (const url of ['javascript:alert(1)', 'data:text/html,<script>alert(1)</script>', '//evil.test/doc', 'file:///secret']) {
    const link = context.testApi.documentLink('TDS', url);
    assert.equal(link.href, undefined, url + ' must not be navigable');
}
assert.equal(context.testApi.documentLink('TDS', 'https://example.com/tds.pdf').href, 'https://example.com/tds.pdf');
let option;
context.testApi.renderKnowledgeGraphChart({ setOption: value => { option = value; } }, { graph: { nodes: [], links: [] } });
assert.equal(option.tooltip.renderMode, 'richText', 'Untrusted chart labels must not become HTML');
const { state, catalogQuery, matchesCatalog } = context.testApi;
state.ids = new Set(['current_1000_175_p', 'other_current_1000_175_p']);
state.retired = {
    old_1000_175_p: { replaced_by: 'current_1000_175_p' },
    missing_1000_175_p: { replaced_by: 'gone_1000_175_p' },
    current_1000_175_p: { replaced_by: 'unrelated' },
};
const lookup = catalogQuery('  OLD_1000_175_P ');
assert.equal(lookup.replacement, 'current_1000_175_p');
assert.equal(matchesCatalog({ id: 'current_1000_175_p' }, lookup), true);
assert.equal(matchesCatalog({ id: 'other_current_1000_175_p' }, lookup), false);
assert.equal(catalogQuery('missing_1000_175_p').replacement, null);
assert.equal(catalogQuery('current_1000_175_p').replacement, null);
assert.equal(catalogQuery('old_1000').replacement, null);
assert.equal(catalogQuery('constructor').replacement, null);
assert.equal(matchesCatalog({ name: 'Lime Green' }, catalogQuery('lime')), true);
console.log('Explorer link, tooltip and ID lookup tests passed');
