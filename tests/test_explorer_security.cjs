const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync(require('node:path').join(__dirname, '../public/app.js'), 'utf8');
const context = {
    window: { location: { pathname: '/', search: '' } },
    document: {
        querySelector: () => null, querySelectorAll: () => [], addEventListener() {},
        createElement: tag => ({ tag, setAttribute() {}, append(...children) { this.children = children; } }),
    }, URL, URLSearchParams,
};
vm.runInNewContext(source.replace(/\}\)\(\);\s*$/, `globalThis.testApi = {
    appendPackageNotice, barcodeNotice, documentLink, renderKnowledgeGraphChart, state, catalogQuery, matchesCatalog,
    spoolCoverage, spoolWeightLabel, catalogLink, elements, restoreCatalogFilters, loadDonkieSummary
};
})();`), context);
for (const url of ['javascript:alert(1)', 'data:text/html,<script>alert(1)</script>', '//evil.test/doc', 'file:///secret']) {
    const link = context.testApi.documentLink('TDS', url);
    assert.equal(link.href, undefined, url + ' must not be navigable');
}
assert.equal(context.testApi.documentLink('TDS', 'https://example.com/tds.pdf').href, 'https://example.com/tds.pdf');
const notice = context.document.createElement("div");
context.testApi.appendPackageNotice(notice, { id: "printwithsmile_asa_refillasawhite_850_175_r" });
assert.equal(notice.children, undefined);
context.testApi.appendPackageNotice(notice, { id: "printwithsmile_pla_refillplawhite_850_175_c" });
assert.equal(notice.children[0].children[1].href, "#explorer?q=8594196454317");
context.testApi.appendPackageNotice(notice, { manufacturer: "Filanora", weight: 50, is_refill: true });
assert.match(notice.children[0].textContent, /loose coil/);
const barcode = "6938936706939";
const pack = { eans: [barcode], weight: 1000, diameter: 1.75, spool_type: "plastic" };
const { barcodeNotice } = context.testApi;
assert.equal(barcodeNotice(barcode, [pack]), "");
assert.equal(barcodeNotice("69389367", [pack, pack]), "");
assert.match(barcodeNotice(barcode, [pack, { ...pack, diameter: 2.85 }]), /multiple sizes/);
assert.match(barcodeNotice(barcode, [pack, { ...pack, spool_type: "cardboard" }]), /spool material/);
assert.match(barcodeNotice(barcode, [pack, { ...pack, eans: null, eans_refill: [barcode], is_refill: true }]), /refill/);
assert.match(barcodeNotice(barcode, [pack, pack]), /multiple products/);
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

const { spoolCoverage, spoolWeightLabel, catalogLink, elements, restoreCatalogFilters, loadDonkieSummary } = context.testApi;
const rows = [
    { manufacturer: 'A & B', spool_weight: 0 },
    { manufacturer: 'A & B', spool_weight: null },
    { manufacturer: 'A & B', spool_weight: 107 },
    { manufacturer: 'All refills', is_refill: true, spool_type: 'cardboard' },
    { manufacturer: 'Other', spool_type: 'refill' },
    { manufacturer: 'Other', spool_weight: 122 },
];
const coverage = spoolCoverage(rows);
assert.equal(coverage.recorded, 2);
assert.equal(coverage.missing, 2);
assert.deepEqual(Array.from(coverage.brands, b => [b.name, b.recorded, b.missing]),
    [['A & B', 1, 2], ['All refills', 0, 0], ['Other', 1, 0]]);
assert.deepEqual(rows.map(spoolWeightLabel),
    ['Not recorded', 'Not recorded', '107 g', 'Not applicable', 'Not applicable', '122 g']);
for (const key of ['manufacturer', 'material', 'diameter', 'spool', 'search']) {
    elements[key] = { value: '', options: [{ value: 'A & B' }] };
}
elements.missingTare = { checked: false };
context.window.location.hash = '#explorer?manufacturer=A+%26+B&tare=missing';
restoreCatalogFilters();
assert.equal(elements.manufacturer.value, 'A & B');
assert.equal(elements.missingTare.checked, true);
assert.equal(catalogLink(), '/' + context.window.location.hash);
assert.equal(catalogLink({ id: 'individual' }), '/#explorer?q=individual');
assert.equal(rows.filter(r => matchesCatalog(r, catalogQuery(''))).length, 2);
context.window.location.hash = '#explorer';
restoreCatalogFilters();
assert.equal(elements.missingTare.checked, false);
assert.equal(rows.filter(r => matchesCatalog(r, catalogQuery(''))).length, 6);

async function testImportData() {
    const nodes = {};
    context.document.querySelector = selector => nodes[selector] ??= {
        hidden: true, replaceChildren(...children) { this.children = children; },
    };
    context.fetch = async () => ({ ok: false, status: 404 });
    await loadDonkieSummary();
    assert.match(nodes['#donkie-status'].textContent, /unavailable/);
    const items = {};
    context.fetch = async path => ({ ok: true, json: async () => path === 'donkie_pending.json'
        ? { version: 1, items } : { upstreams: { spoolmandb_upstream: { last_import_date: '2026-12-26' } } } });
    await loadDonkieSummary();
    assert.equal(nodes['#donkie-date'].dateTime, '2026-12-26');
    assert.match(nodes['#donkie-status'].textContent, /No items/);
    items['<img src=x>'] = { manufacturer: '<script>', reason: '<a href="javascript:alert(1)">' };
    await loadDonkieSummary();
    const [brand, reason, id] = nodes['#donkie-items'].children[0].children;
    assert.equal(brand.textContent, '<script>');
    assert.equal(typeof reason, 'string');
    assert.equal(id.textContent, '<img src=x>');
    assert.equal(nodes['#donkie-review'].hidden, false);
}
testImportData().then(() => console.log('Explorer security, ID lookup, spool coverage and import tests passed'));
