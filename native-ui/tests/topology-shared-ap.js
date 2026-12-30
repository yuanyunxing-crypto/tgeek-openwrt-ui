const fs = require('fs');
const assert = require('assert');
const src = fs.readFileSync(process.argv[2], 'utf8');
const prefix = src.slice(0, src.indexOf('return baseclass.extend({'));
const project = new Function(prefix + '\nreturn projectNodes;')();

function fixture(port, manual) {
  return [
    { id: 'router', kind: 'router', info: {} },
    { id: 'sw', parent: 'router', kind: 'switch', info: {} },
    { id: 'ge4', parent: 'sw', kind: 'switch_port', state: 'up', info: {} },
    { id: 'ge5', parent: 'sw', kind: 'switch_port', state: 'up', info: {} },
    { id: 'shared', parent: 'ge4', kind: 'group', info: { shared_downstream: true } },
    { id: 'ap', parent: 'shared', kind: 'wifi', link: 'learned',
      info: { switch_port: port, manual_parent: manual } }
  ];
}
function ap(rows) { return project(rows, true).find(n => n.id === 'ap'); }
assert.strictEqual(ap(fixture('ge4', 'router')).parent, 'ge4');
assert.strictEqual(ap(fixture('ge4', 'ge5')).parent, 'ge5');
assert.strictEqual(ap(fixture('ge5', 'router')).parent, 'router');
console.log('AP shared group, generic and explicit manual parent passed');
