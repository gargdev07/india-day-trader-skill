// Offline rendering smoke test. No browser, broker, HTTP requests or persisted data.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync(require.resolve('../india_quant/ops/dashboard.html'), 'utf8');
const script = html.split('<script>')[1].split('</script>')[0];
new vm.Script(script);
const nodes = {};
const document = {
  getElementById(id) {
    return nodes[id] ||= {value:'', dataset:{}, querySelector:()=>null};
  },
  addEventListener(){}
};
const context = vm.createContext({document,window:{addEventListener(){}},location:{hash:''}});
vm.runInContext(script.slice(0,script.indexOf('load();setInterval(load,')),context);
const run = expression => vm.runInContext(expression, context);
run(`S={day:'2026-12-22',today:'2026-12-22',now:'2026-12-22T16:00:00+05:30',
  main_book:{},shadow_book:{},daily_engine:{},news:{sources:{}},events:[],kotak:{},
  server:{pid:1},supervisor:{},audit:{totals:{strategies:0},strategies:[]}};shell()`);
assert.equal(nodes.nav.innerHTML.match(/data-go=/g).length,11);
for (const page of run('Object.keys(VIEW)')){
  const markup=run('VIEW['+JSON.stringify(page)+']()');
  assert.match(markup,/<h1>/,page);
}
assert.match(run('pOverview()'),/No recorded market feed/);
run(`D.release={monthly:[],live_enabled:false,diagnostics:{affordable_revision:{
  account:{total_return_pct:10},monthly_returns:[{month:"2025-01",stock_return:0.1,control_return:0.05}]
}}}`);
const research=run('pOverview()');
assert.match(research,/Historical simulation/);
assert.match(research,/Strategy \+10.00%/);
assert.doesNotMatch(research,/data-act="tf"/);
assert.match(run('referenceCoverage({reference_gaps:{day:{cm:"ok",fo:"not_cached"}}})'),/1 of 2/);
assert.match(run('collectionJobs({kotak:{state:"FAILED",phase:"access token"}})'),/FAILED/);
assert.match(run('inr(1000)'),/\u20b91,000/);
console.log('Dashboard render checks passed');
