// Run with Node and Playwright's Chromium installed. By default all requests
// stay in the test. To exercise a live service, pass the URL for a temporary
// project populated with the project fixture from test_ao_records.py.
const assert = require('node:assert/strict')
const path = require('node:path')
const { chromium } = require('playwright')
const frontend = path.resolve(__dirname, '../skills/calc-ao/frontend')

const nodes = []
const edges = []
const terms = ['rq', 'spec', 'task', 'run', 'report', 'extra'].map(id => ({
  id, name: id, label: id, description: '定义 ' + id, attributes: ['id', 'title']
}))
const relations = [
  ['rq','spec','has_spec'], ['spec','task','has_task'], ['task','run','has_run'],
  ['task','task','depends_on'], ['report','rq','references'], ['report','spec','references']
].map(([source,target,relation]) => ({ source,target,relation }))
function add(kind, id, parent, current = false) {
  const key = parent ? parent + '/' + id : id
  nodes.push({key, kind, id, title: '<b>标题</b>', status: 'active', summary: '摘要',
    doc_path: 'spec.md', source_line: 27, current, data_path: key})
  if (parent) edges.push({source: parent, target: key, relation: 'has_' + kind})
  return key
}
const rq = add('rq', 'RQ-001')
const spec = add('spec', 'SPEC-001', rq)
const first = add('task', 'TASK-001', spec)
const task = add('task', 'TASK-002', spec)
add('run', 'RUN-001', first)
const run = add('run', 'RUN-001', task, true)
const report = add('report', 'REPORT-001')
edges.push({source: task, target: first, relation: 'depends_on'})
for (const target of [rq, spec]) edges.push({source: report, target, relation: 'references'})

async function test() {
  const live = process.argv[2]
  const browser = await chromium.launch({executablePath: process.env.CHROMIUM_PATH})
  const errors = []
  try {
    const page = await browser.newPage({viewport: {width: 1360, height: 880}})
    page.on('pageerror', err => errors.push(err.message))
    page.setDefaultTimeout(3000)
    if (!live) await page.route('**/*', async route => {
      const url = new URL(route.request().url())
      if (url.origin !== 'http://127.0.0.1') return route.abort()
      if (!url.pathname.startsWith('/api/')) {
        const filename = url.pathname === '/' ? 'index.html' : url.pathname.slice(1)
        return route.fulfill({path: path.join(frontend, filename)})
      }
      assert.equal(route.request().headers()['x-ao-context'], 'abc')
      if (url.pathname === '/api/projects') {
        return route.fulfill({json: {projects: [{id:'full',title:'项目'}, {id:'empty',title:'空库'}]}})
      }
      const full = url.searchParams.get('project') === 'full'
      return route.fulfill({json: {
        nodes: full ? nodes : [], edges: full ? edges : [], ontology: {terms, relations},
        warnings: full ? ['未核实'] : []
      }})
    })
    await page.goto(live || 'http://127.0.0.1/#abc')
    const click = text => page.getByRole('button', {name:text, exact:true}).click()
    const cards = page.locator('[data-node]')
    const card = key => page.locator('[data-node="'+key+'"] .inspect')
    const panel = page.locator('aside')
    async function showTree() {
      const expand = page.getByRole('button', {name:'＋ 展开一层'})
      for (let i=0; i<3 && await expand.isEnabled(); i++) await expand.click()
      const reportButton = page.locator('[data-node="'+rq+'"]').getByRole('button', {name:'＋ Report'})
      if (await reportButton.count()) await reportButton.click()
    }
    const count = async size => assert.equal(await cards.count(), size)
    const box = async () => page.locator('[data-node="'+task+'"] .inspect').boundingBox()
    const edge = (a,b) => page.locator('[data-source="'+a+'"][data-target="'+b+'"]').getAttribute('d')
    async function drag(point, dx, dy) {
      await page.mouse.move(point.x,point.y)
      await page.mouse.down()
      await page.mouse.move(point.x+dx,point.y+dy,{steps:8})
      await page.mouse.up()
    }
    await page.locator('.inspect').waitFor()
    await count(1)
    assert.doesNotMatch(await page.locator('body').innerText(), /未核实/)
    assert.equal(await page.getByText('全部展开',{exact:true}).count(),0)
    const width = async () => (await page.locator('.canvas').boundingBox()).width
    const fullWidth = await width()
    await card(rq).click()
    assert.equal(await panel.count(),0)
    await card(rq).dblclick()
    assert.ok(await width() < fullWidth)
    await click('关闭详情')
    assert.equal(await panel.count(),0)
    assert.equal(await width(),fullWidth)
    for (const n of [2,4,6]) {
      await click('＋ 展开一层')
      await count(n)
    }
    await showTree()
    await count(7)
    assert.equal(await page.locator('[data-source="'+task+'"][data-target="'+first+'"]').count(), 0)
    assert.doesNotMatch(await page.locator('.legend').innerText(), /任务依赖/)
    const coord = async (key,axis) => Number(await page.locator('[data-node="'+key+'"]').getAttribute(axis))
    assert.ok(Math.abs(await coord(task,'x') - await coord(first,'x') - 302.4)<.01)
    assert.equal(await coord(task,'y') - await coord(spec,'y'),216)
    await click('放大')
    const before = await box()
    const above = await edge(spec, task)
    const below = await edge(task, run)
    await drag({x:before.x+35,y:before.y+25}, 43, -19)
    const after = await box()
    assert.ok(Math.abs(after.x-before.x-43)<1 && Math.abs(after.y-before.y+19)<1)
    assert.notEqual(await edge(spec,task),above)
    assert.notEqual(await edge(task,run),below)
    await count(7)
    await card(task).click()
    assert.equal(await panel.count(),0)
    await card(task).dblclick()
    assert.match(await page.locator('aside h2').innerText(), /TASK-002/)
    assert.match(await panel.innerText(), /depends_on/)
    const beforePan = await box()
    const canvas = await page.locator('.forest').boundingBox()
    await drag({x:canvas.x+20,y:canvas.y+20}, 13, 7)
    assert.ok(Math.abs((await box()).x-beforePan.x-13)<1)
    await click('重置布局')
    await count(7)
    await click('− 收起 2 Task')
    await count(3)
    await click('↶ 返回')
    await count(7)
    await click('收起全部')
    await page.locator('#search').fill('RUN-001')
    assert.equal(await page.locator('#results button').count(), 2)
    await page.locator('#results button').filter({hasText: '★'}).click()
    assert.match(await page.locator('aside').innerText(), /★ Current/)
    assert.match(await page.locator('aside').innerText(), live ? /SPEC-001-a.md · L/ : /spec.md · L27/)
    if (!live) assert.match(await page.locator('aside').innerText(), /<b>标题<\/b>/)
    await click('本体视图 Schema')
    assert.equal(await page.locator('[data-source="task"][data-target="task"]').count(), 0)
    assert.equal(await page.locator('[data-source="spec"][data-target="task"]').count(), 1)
    assert.equal(await page.locator('.schema-card').count(), live ? 5 : 6)
    assert.doesNotMatch(await page.locator('body').innerText(), /未核实/)
    await click('关闭详情')
    await page.locator('.schema-card.sel').dblclick()
    assert.equal(await panel.count(),1)
    await click('实例视图 Instance')
    assert.match(await page.locator('aside').innerText(), /★ Current/)
    await showTree()
    await click('关闭详情')
    await click('适配')
    const original = await box()
    await drag({x:original.x+25,y:original.y+25}, 20, 10)
    assert.notDeepEqual(await box(), original)
    await page.reload()
    await page.locator('.inspect').waitFor()
    await count(1)
    await showTree()
    assert.deepEqual(await box(), original)
    if (!live) {
      await page.selectOption('#project', 'empty')
      await page.getByText('当前项目 · 0 条实例').waitFor()
      await click('本体视图 Schema')
      await page.getByRole('button',{name:'extra',exact:true}).dblclick()
      assert.match(await page.locator('aside').innerText(), /定义 extra/)
    }
    assert.deepEqual(errors, [])
    console.log('AO Lite browser checks passed')
  } finally {
    await browser.close()
  }
}
test().catch(error => { console.error(error); process.exitCode = 1 })
