import {createApp} from './vue.js'
import { createElementVNode as _createElementVNode, openBlock as _openBlock, createElementBlock as _createElementBlock, renderList as _renderList, Fragment as _Fragment, toDisplayString as _toDisplayString, normalizeClass as _normalizeClass, vModelText as _vModelText, withKeys as _withKeys, withDirectives as _withDirectives, normalizeStyle as _normalizeStyle, createTextVNode as _createTextVNode, createCommentVNode as _createCommentVNode, unref as _unref, withModifiers as _withModifiers, createStaticVNode as _createStaticVNode } from "./vue.js"

const _hoisted_1 = ["value", "disabled"]
const _hoisted_2 = ["value"]
const _hoisted_3 = { key: 0 }
const _hoisted_4 = { class: "tabs" }
const _hoisted_5 = ["disabled"]
const _hoisted_6 = { class: "push search" }
const _hoisted_7 = {
  key: 0,
  id: "results"
}
const _hoisted_8 = ["onClick"]
const _hoisted_9 = { key: 0 }
const _hoisted_10 = {
  key: 0,
  class: "empty"
}
const _hoisted_11 = {
  key: 1,
  class: "empty error",
  role: "alert"
}
const _hoisted_12 = {
  key: 2,
  class: "empty"
}
const _hoisted_13 = ["disabled"]
const _hoisted_14 = ["disabled"]
const _hoisted_15 = ["disabled"]
const _hoisted_16 = { class: "hint" }
const _hoisted_17 = {
  key: 0,
  class: "summary row"
}
const _hoisted_18 = ["onClick"]
const _hoisted_19 = { class: "push" }
const _hoisted_20 = {
  key: 1,
  class: "empty"
}
const _hoisted_21 = ["viewBox"]
const _hoisted_22 = ["id"]
const _hoisted_23 = ["fill"]
const _hoisted_24 = ["transform"]
const _hoisted_25 = ["data-source", "data-target", "d", "stroke", "stroke-dasharray", "marker-end"]
const _hoisted_26 = ["x", "y"]
const _hoisted_27 = ["data-node", "x", "y"]
const _hoisted_28 = ["title", "aria-label", "onClick"]
const _hoisted_29 = { class: "itop" }
const _hoisted_30 = { class: "caption" }
const _hoisted_31 = { class: "acts" }
const _hoisted_32 = ["aria-expanded", "onClick"]
const _hoisted_33 = ["aria-expanded", "onClick"]
const _hoisted_34 = ["onClick"]
const _hoisted_35 = ["x", "y"]
const _hoisted_36 = ["onClick", "aria-label"]
const _hoisted_37 = { class: "legend hint" }
const _hoisted_38 = { class: "detail" }
const _hoisted_39 = ["onClick"]
const _hoisted_40 = { class: "key" }
const _hoisted_41 = { class: "detail" }
const _hoisted_42 = ["href"]
const _hoisted_43 = {
  key: 0,
  class: "mono"
}
const _hoisted_44 = ["onClick"]
const _hoisted_45 = { key: 3 }
const _hoisted_46 = ["onClick"]

import { computed, nextTick, onMounted, ref, shallowRef } from './vue.js'

const spacing = 1.2

const App = {
  __name: 'App',
  setup(__props) {

const titles = { rq: 'RQ', spec: 'Spec', task: 'Task', run: 'Run', report: 'Report' }
const colors = { rq: '#63deca', spec: '#86baff', task: '#c2a2ff', run: '#ffb476', report: '#ff97bd' }
const summaryLabels = { rq: '科学问题', spec: '研究目标', run: '计算结果摘要' }
const strokes = ['#92a9b9', '#ffbd72', '#56d6ba']
const projects = ref([])
const project = ref('')
const error = ref('')
const loading = ref(true)
const snapshot = shallowRef(null)
const instance = ref(true)
const selected = ref('')
const kind = ref('rq')
const open = ref(new Set())
const reports = ref(new Set())
const history = ref([])
const remembered = new Map()
const offsets = ref(new Map())
const search = ref('')
const map = ref(null)
const panel = ref(null)
const detailsOpen = ref(false)
const camera = ref({ x: 0, y: 0, scale: 1 })
const moving = ref('')
let drag
let pending

function documentUrl(node) {
  const params = new URLSearchParams({project: project.value, key: node.key})
  return '/source.html?' + params + location.hash
}

async function request(path, signal) {
  const response = await fetch(path, {
    headers: { 'X-AO-Context': location.hash.slice(1) },
    signal, cache: 'no-store'
  })
  const data = await response.json()
  if (!response.ok) throw new Error(data.detail || data.error || response.statusText)
  return data
}

async function load(id) {
  pending?.abort()
  const controller = new AbortController()
  pending = controller
  detailsOpen.value = false
  snapshot.value = null
  loading.value = true
  error.value = ''
  try {
    if (!id) {
      projects.value = (await request('/api/projects', controller.signal)).projects
      id = projects.value[0]?.id
    }
    if (!id) return
    project.value = id
    snapshot.value = await request('/api/snapshot?project=' + encodeURIComponent(id), controller.signal)
    history.value = []
    remembered.clear()
    open.value.clear()
    reports.value.clear()
    offsets.value.clear()
    instance.value = true
    kind.value = 'rq'
    selected.value = records('rq')[0]?.key || ''
    refresh()
  } catch (err) {
    if (!controller.signal.aborted) error.value = err.message
  } finally {
    if (pending === controller) loading.value = false
  }
}

onMounted(() => {
  load()
  window.addEventListener('hashchange', () => load())
  document.addEventListener('click', event => {
    if (!event.target.closest('.search')) search.value = ''
  })
})

const terms = computed(() => snapshot.value?.ontology.terms || [])
const nodes = computed(() => snapshot.value?.nodes || [])
const links = computed(() => snapshot.value?.edges || [])
const byKey = computed(() => new Map(nodes.value.map(node => [node.key, node])))
const records = type => nodes.value.filter(node => node.kind === type)
const label = type => titles[type] || type
const color = type => colors[type] || '#89ccd7'
const term = computed(() => terms.value.find(t => t.id === kind.value))
const current = computed(() => byKey.value.get(selected.value))
const children = computed(() => {
  const result = new Map()
  for (const edge of links.value) {
    if (!edge.relation.startsWith('has_')) continue
    if (!result.has(edge.source)) result.set(edge.source, [])
    result.get(edge.source).push(edge.target)
  }
  return result
})
const kids = key => children.value.get(key) || []
const references = computed(() => links.value.filter(edge => edge.relation === 'references'))
const hasReport = key => references.value.some(edge => edge.target === key)
const parent = key => byKey.value.get(key.slice(0, key.lastIndexOf('/')))
function chain(key) {
  const path = []
  for (let node = byKey.value.get(key); node; node = parent(node.key)) path.unshift(node)
  return path
}

const visible = computed(() => {
  const keys = new Set()
  function visit(key) {
    keys.add(key)
    if (open.value.has(key)) kids(key).forEach(visit)
  }
  for (const root of records('rq')) visit(root.key)
  for (const {source, target} of references.value) {
    if (keys.has(target) && reports.value.has(target)) keys.add(source)
  }
  if (current.value?.kind === 'report') keys.add(selected.value)
  for (const report of records('report')) {
    if (!references.value.some(edge => edge.source === report.key)) keys.add(report.key)
  }
  return keys
})
const canExpand = computed(() => [...visible.value].some(key => kids(key).length && !open.value.has(key)))
const paths = computed(() => {
  const result = new Set(chain(selected.value).map(node => node.key))
  function trace(key) {
    for (const child of kids(key)) {
      if (!visible.value.has(child)) continue
      result.add(child)
      trace(child)
    }
  }
  trace(selected.value)
  return result
})
const related = computed(() => {
  const edges = instance.value ? links.value : snapshot.value.ontology.relations
  return edges.filter(edge => edge.source === selected.value || edge.target === selected.value)
    .map(edge => {
      const outgoing = edge.source === selected.value
      const key = outgoing ? edge.target : edge.source
      const item = instance.value ? byKey.value.get(key) : terms.value.find(t => t.id === key)
      return { item, text: (outgoing ? '→ ' : '← ') + edge.relation }
    }).filter(row => row.item)
})
const results = computed(() => {
  const query = search.value.trim().toLowerCase()
  if (!query) return []
  return (instance.value ? nodes.value : terms.value).filter(item =>
    [item.id, item.key, item.title, item.label, item.name, item.summary].join(' ').toLowerCase().includes(query))
})

function save() {
  if (instance.value && selected.value) remembered.set(kind.value, selected.value)
  history.value.push({
    instance: instance.value, selected: selected.value, kind: kind.value,
    open: new Set(open.value), reports: new Set(reports.value), camera: camera.value
  })
}

function back() {
  const state = history.value.pop()
  if (!state) return
  instance.value = state.instance
  selected.value = state.selected
  kind.value = state.kind
  open.value = state.open
  reports.value = state.reports
  camera.value = state.camera
  refresh(true)
}

function reveal(key) {
  const path = chain(key)
  for (const ancestor of path.slice(0, -1)) open.value.add(ancestor.key)
  if (byKey.value.get(key)?.kind === 'report') {
    for (const ref of references.value.filter(edge => edge.source === key)) {
      reveal(ref.target)
      reports.value.add(ref.target)
    }
  }
}

function selectCard(event, item) {
  // Keep the node under the pointer between clicks, including when zoomed out.
  if (event.detail < 2 && selected.value !== (item.key || item.id)) pick(item, true)
  if (event.detail === 0) detailsOpen.value = true
}

function pick(item, fromCard = false) {
  save()
  const key = item.key || item.id
  const keep = instance.value && visible.value.has(key)
  kind.value = item.kind || item.id
  selected.value = key
  if (instance.value && !keep) reveal(key)
  refresh(keep || fromCard, instance.value && !fromCard)
}

function switchView(showInstances, type = kind.value) {
  if (instance.value === showInstances && kind.value === type) return
  save()
  instance.value = showInstances
  kind.value = type
  selected.value = showInstances ? remembered.get(type) || records(type)[0]?.key || '' : type
  if (showInstances) reveal(selected.value)
  refresh()
}

function branch(node, set) {
  save()
  if (set.has(node.key)) set.delete(node.key)
  else set.add(node.key)
  selected.value = node.key
  kind.value = node.kind
  refresh()
}

function layer(action) {
  save()
  if (action === 'collapse') {
    open.value.clear()
    reports.value.clear()
    kind.value = 'rq'
    selected.value = records('rq')[0]?.key || ''
  } else {
    for (const key of visible.value) if (kids(key).length) open.value.add(key)
  }
  refresh()
}

function refresh(keep = false, focus = false) {
  search.value = ''
  nextTick(() => {
    if (panel.value) panel.value.scrollTop = 0
    if (!keep) fit()
    if (focus && map.value) {
      const card = map.value.querySelector('.chosen')?.getBoundingClientRect()
      const view = map.value.getBoundingClientRect()
      if (card && (card.width < 150 || card.left < view.left || card.right > view.right ||
                   card.top < view.top || card.bottom > view.bottom)) center()
    }
  })
}

// Each subtree occupies a contiguous span of leaf columns. Reports share a
// separate column regardless of how many visible references point to them.
const columnStep = 252 * spacing
const rowStep = 180 * spacing
const reportStep = 165 * spacing
const layout = computed(() => {
  const positions = new Map()
  if (!instance.value) {
    const fixed = { rq: [250,70], spec: [250,220], task: [250,370], run: [250,520], report: [625,145] }
    let extra = 0
    for (const t of terms.value) {
      const [x,y] = fixed[t.id] || [625, 520 + 125 * extra++]
      positions.set(t.id, { x: 250 + (x-250)*spacing, y: 70 + (y-70)*spacing })
    }
    return { positions, width: 800 + 375*(spacing-1), height: 140 + (450 + 125*Math.max(0, extra-1))*spacing }
  }
  const reportNodes = records('report').filter(node => visible.value.has(node.key))
  const margin = reportNodes.length ? columnStep : 0
  let columns = 0
  let depth = 0
  function place(key, level) {
    const start = columns
    const children = open.value.has(key) ? kids(key) : []
    if (!children.length) columns++
    else children.forEach(child => place(child, level + 1))
    depth = Math.max(depth, level)
    positions.set(key, { x: margin + 126 + (start + columns - 1) * columnStep / 2, y: 82 + level * rowStep })
  }
  for (const root of records('rq')) place(root.key, 0)
  reportNodes.forEach((node, index) => positions.set(node.key, { x: 126, y: 82 + 44*spacing + index * reportStep }))
  return {
    positions, width: Math.max(252, margin + 252 + (columns-1) * columnStep),
    height: Math.max(164 + depth * rowStep, 210 + (reportNodes.length-1) * reportStep + 44*(spacing-1))
  }
})

const points = computed(() => {
  const result = new Map()
  for (const [key, point] of layout.value.positions) {
    const offset = instance.value && offsets.value.get(key)
    result.set(key, { x: point.x + (offset?.x || 0), y: point.y + (offset?.y || 0) })
  }
  return result
})

function route(edge) {
  const {source, target, relation} = edge
  const isTask = key => instance.value ? byKey.value.get(key)?.kind === 'task' : key === 'task'
  if (isTask(source) && isTask(target)) return
  const a = points.value.get(source)
  const b = points.value.get(target)
  if (!a || !b) return
  const ref = relation === 'references'
  if (instance.value && ref && !reports.value.has(target)) return
  const active = instance.value && paths.value.has(source) && paths.value.has(target)
  const style = ref ? 1 : active ? 2 : 0
  const {x,y} = a
  const {x: u,y: v} = b
  const middle = (x + u) / 2
  const half = (y + v) / 2
  let d
  let tx = middle
  let ty = half
  if (source === target) {
    d = `M${x+109} ${y-16} C${x+340} ${y-110} ${x+340} ${y+110} ${x+112} ${y+16}`
    tx = x + 235
  } else if (ref || Math.abs(v-y) < 130) {
    const sign = Math.sign(u-x) || 1
    const h = instance.value ? 108 : 109
    const start = x + sign*h
    const end = u - sign*(h+4)
    d = `M${start} ${y} C${middle} ${y} ${middle} ${v} ${end} ${v}`
  } else {
    const sign = Math.sign(v-y)
    const h = instance.value ? 62 : 42
    const start = y + sign*h
    const end = v - sign*(h+4)
    d = `M${x} ${start} V${half} H${u} V${end}`
  }
  return { ...edge, d, style, tx, ty }
}
const lines = computed(() => (instance.value ? links.value : snapshot.value.ontology.relations)
  .map(route).filter(Boolean))

function fit() {
  if (!map.value || !points.value.size) return
  const { width, height } = layout.value
  const screen = map.value.getScreenCTM().a
  let scale = Math.min(1.1 / screen, 1)
  let x = 0
  let y = 0
  if (instance.value && offsets.value.size) {
    const coords = [...points.value.values()]
    const xs = coords.map(p => p.x)
    const ys = coords.map(p => p.y)
    const left = Math.min(...xs)
    const top = Math.min(...ys)
    const right = Math.max(...xs)
    const bottom = Math.max(...ys)
    scale = Math.min(scale, width / (right-left+252), height / (bottom-top+164))
    x = (width-left-right) * scale/2
    y = (height-top-bottom) * scale/2
  }
  camera.value = { x, y, scale }
}

function center() {
  const point = points.value.get(selected.value)
  if (!point || !map.value) return
  const scale = 1.08 / map.value.getScreenCTM().a
  const { width, height } = layout.value
  camera.value = { scale, x: (width/2-point.x)*scale, y: (height/2-point.y)*scale }
}

function zoom(factor) {
  const {x,y,scale} = camera.value
  const next = Math.max(.05, Math.min(20, scale*factor))
  camera.value = { x: x*next/scale, y: y*next/scale, scale: next }
}
const transform = computed(() => {
  const {x,y,scale} = camera.value
  const {width,height} = layout.value
  return `translate(${x+width*(1-scale)/2} ${y+height*(1-scale)/2}) scale(${scale})`
})

function startDrag(event) {
  if (event.button !== 0 || drag || event.target.closest('.acts,.schema-card')) return
  const key = event.target.closest('[data-node]')?.dataset.node
  const base = key ? offsets.value.get(key) || {x:0,y:0} : camera.value
  const scale = map.value.getScreenCTM().a * (key ? camera.value.scale : 1)
  drag = { key, base, scale, x: event.clientX, y: event.clientY, pointer: event.pointerId }
}

function move(event) {
  if (!drag || drag.pointer !== event.pointerId) return
  const dx = event.clientX - drag.x
  const dy = event.clientY - drag.y
  if (!drag.started) {
    if (Math.hypot(dx,dy) < 5) return
    drag.started = true
    map.value.setPointerCapture(event.pointerId)
    moving.value = drag.key || ''
  }
  const x = drag.base.x + dx/drag.scale
  const y = drag.base.y + dy/drag.scale
  if (drag.key) offsets.value.set(drag.key, {x,y})
  else camera.value = { ...camera.value, x, y }
}

function stop(event) {
  if (drag?.pointer !== event.pointerId) return
  drag = undefined
  moving.value = ''
}

return (_ctx, _cache) => {
  return (_openBlock(), _createElementBlock(_Fragment, null, [
    _createElementVNode("header", null, [
      _cache[20] || (_cache[20] = _createStaticVNode("<svg viewBox=\"0 0 32 32\" aria-hidden=\"true\"><path d=\"M6 23L16 6 26 23Z\" stroke=\"#82e4ca\" stroke-width=\"2\" fill=\"none\"></path><g fill=\"#82e4ca\"><circle cx=\"6\" cy=\"23\" r=\"4\"></circle><circle cx=\"16\" cy=\"6\" r=\"4\"></circle><circle cx=\"26\" cy=\"23\" r=\"4\"></circle></g></svg><strong>AO Lite</strong>", 2)),
      _createElementVNode("select", {
        id: "project",
        "aria-label": "项目",
        value: project.value,
        disabled: loading.value || !projects.value.length,
        onChange: _cache[0] || (_cache[0] = $event => (load($event.target.value)))
      }, [
        (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(projects.value, (entry) => {
          return (_openBlock(), _createElementBlock("option", {
            key: entry.id,
            value: entry.id
          }, _toDisplayString(entry.title), 9 /* TEXT, PROPS */, _hoisted_2))
        }), 128 /* KEYED_FRAGMENT */))
      ], 40 /* PROPS, NEED_HYDRATION */, _hoisted_1),
      _cache[21] || (_cache[21] = _createElementVNode("span", { class: "push" }, "科研关系图谱 · 本地项目", -1 /* CACHED */))
    ]),
    (snapshot.value)
      ? (_openBlock(), _createElementBlock("nav", _hoisted_3, [
          _createElementVNode("div", _hoisted_4, [
            _createElementVNode("button", {
              id: "schema",
              class: _normalizeClass({on: !instance.value}),
              onClick: _cache[1] || (_cache[1] = $event => (switchView(false)))
            }, "本体视图 Schema", 2 /* CLASS */),
            _createElementVNode("button", {
              id: "instances",
              class: _normalizeClass({on: instance.value}),
              onClick: _cache[2] || (_cache[2] = $event => (switchView(true)))
            }, "实例视图 Instance", 2 /* CLASS */)
          ]),
          _createElementVNode("button", {
            id: "back",
            disabled: !history.value.length,
            onClick: back
          }, "↶ 返回", 8 /* PROPS */, _hoisted_5),
          _createElementVNode("div", _hoisted_6, [
            _withDirectives(_createElementVNode("input", {
              id: "search",
              "onUpdate:modelValue": _cache[3] || (_cache[3] = $event => ((search).value = $event)),
              placeholder: "搜索术语、编号或标题",
              "aria-label": "搜索",
              onKeydown: [
                _cache[4] || (_cache[4] = _withKeys($event => (search.value = ''), ["esc"])),
                _cache[5] || (_cache[5] = _withKeys($event => (results.value.length && pick(results.value[0])), ["enter"]))
              ]
            }, null, 544 /* NEED_HYDRATION, NEED_PATCH */), [
              [_vModelText, search.value]
            ]),
            (search.value.trim())
              ? (_openBlock(), _createElementBlock("div", _hoisted_7, [
                  (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(results.value, (item) => {
                    return (_openBlock(), _createElementBlock("button", {
                      key: item.key || item.id,
                      class: "item",
                      onClick: $event => (pick(item))
                    }, [
                      _createElementVNode("span", {
                        class: "tag",
                        style: _normalizeStyle({'--c':color(item.kind || item.id)})
                      }, _toDisplayString(label(item.kind || item.id)), 5 /* TEXT, STYLE */),
                      _createTextVNode(" " + _toDisplayString(instance.value ? item.id : '') + " " + _toDisplayString(item.title || item.label) + " " + _toDisplayString(item.current ? '★' : '') + " ", 1 /* TEXT */),
                      _createElementVNode("small", null, _toDisplayString(item.key || item.name), 1 /* TEXT */)
                    ], 8 /* PROPS */, _hoisted_8))
                  }), 128 /* KEYED_FRAGMENT */)),
                  (!results.value.length)
                    ? (_openBlock(), _createElementBlock("small", _hoisted_9, "没有匹配项"))
                    : _createCommentVNode("v-if", true)
                ]))
              : _createCommentVNode("v-if", true)
          ])
        ]))
      : _createCommentVNode("v-if", true),
    _createElementVNode("main", null, [
      (loading.value)
        ? (_openBlock(), _createElementBlock("div", _hoisted_10, "正在读取项目…"))
        : (error.value)
          ? (_openBlock(), _createElementBlock("div", _hoisted_11, _toDisplayString(error.value), 1 /* TEXT */))
          : (!snapshot.value)
            ? (_openBlock(), _createElementBlock("div", _hoisted_12, "当前项目列表为空。请在调用项目中告诉智能体要添加哪个项目，然后刷新页面。"))
            : (_openBlock(), _createElementBlock("div", {
                key: 3,
                class: _normalizeClass(["layout", {withDetails:detailsOpen.value && term.value}])
              }, [
                _createElementVNode("section", {
                  class: _normalizeClass(["canvas", instance.value ? 'workspace' : 'schema'])
                }, [
                  _createElementVNode("div", {
                    class: _normalizeClass(["row", {toolbar:instance.value}])
                  }, [
                    (instance.value)
                      ? (_openBlock(), _createElementBlock(_Fragment, { key: 0 }, [
                          _createElementVNode("button", {
                            class: "more",
                            disabled: !canExpand.value,
                            onClick: _cache[6] || (_cache[6] = $event => (layer('next')))
                          }, "＋ 展开一层", 8 /* PROPS */, _hoisted_13),
                          _createElementVNode("button", {
                            disabled: !nodes.value.length,
                            onClick: _cache[7] || (_cache[7] = $event => (layer('collapse')))
                          }, "收起全部", 8 /* PROPS */, _hoisted_14),
                          _createElementVNode("button", {
                            onClick: _cache[8] || (_cache[8] = $event => {offsets.value.clear(); fit()})
                          }, "重置布局"),
                          _createElementVNode("button", {
                            class: "push",
                            disabled: !current.value,
                            onClick: center
                          }, "定位选中", 8 /* PROPS */, _hoisted_15)
                        ], 64 /* STABLE_FRAGMENT */))
                      : (_openBlock(), _createElementBlock(_Fragment, { key: 1 }, [
                          _cache[22] || (_cache[22] = _createElementVNode("strong", null, "科研本体", -1 /* CACHED */)),
                          _createElementVNode("span", _hoisted_16, _toDisplayString(terms.value.length) + " 个术语 · " + _toDisplayString(snapshot.value.ontology.relations.length) + " 类关系", 1 /* TEXT */)
                        ], 64 /* STABLE_FRAGMENT */)),
                    _createElementVNode("button", {
                      class: _normalizeClass({push:!instance.value}),
                      "aria-label": "缩小",
                      onClick: _cache[9] || (_cache[9] = $event => (zoom(.82)))
                    }, "−", 2 /* CLASS */),
                    _createElementVNode("button", { onClick: fit }, "适配"),
                    _createElementVNode("button", {
                      "aria-label": "放大",
                      onClick: _cache[10] || (_cache[10] = $event => (zoom(1.22)))
                    }, "＋")
                  ], 2 /* CLASS */),
                  (instance.value)
                    ? (_openBlock(), _createElementBlock("div", _hoisted_17, [
                        (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(terms.value, (t) => {
                          return (_openBlock(), _createElementBlock("button", {
                            key: t.id,
                            class: _normalizeClass({sel:kind.value===t.id}),
                            onClick: $event => (switchView(true,t.id))
                          }, [
                            _createTextVNode(_toDisplayString(label(t.id)) + " ", 1 /* TEXT */),
                            _createElementVNode("b", null, _toDisplayString(records(t.id).length), 1 /* TEXT */)
                          ], 10 /* CLASS, PROPS */, _hoisted_18))
                        }), 128 /* KEYED_FRAGMENT */)),
                        _createElementVNode("small", _hoisted_19, "已显示 " + _toDisplayString(visible.value.size) + " / " + _toDisplayString(nodes.value.length), 1 /* TEXT */)
                      ]))
                    : _createCommentVNode("v-if", true),
                  (instance.value && !nodes.value.length)
                    ? (_openBlock(), _createElementBlock("div", _hoisted_20, "当前项目 · 0 条实例"))
                    : (_openBlock(), _createElementBlock("svg", {
                        key: 2,
                        ref_key: "map",
                        ref: map,
                        class: _normalizeClass(["map", {forest:instance.value}]),
                        viewBox: '0 0 '+layout.value.width+' '+layout.value.height,
                        onPointerdown: startDrag,
                        onPointermove: move,
                        onPointerup: stop,
                        onPointercancel: stop,
                        onLostpointercapture: stop,
                        onPointerleave: _cache[14] || (_cache[14] = $event => (!map.value.hasPointerCapture($event.pointerId) && stop($event))),
                        onWheel: _cache[15] || (_cache[15] = _withModifiers($event => (!_unref(drag) && zoom($event.deltaY > 0 ? .9 : 1.1)), ["prevent"]))
                      }, [
                        _createElementVNode("defs", null, [
                          (_openBlock(), _createElementBlock(_Fragment, null, _renderList(strokes, (stroke, i) => {
                            return _createElementVNode("marker", {
                              id: 'arr'+i,
                              key: i,
                              viewBox: "0 0 10 10",
                              refX: "9",
                              refY: "5",
                              markerWidth: "5",
                              markerHeight: "5",
                              orient: "auto"
                            }, [
                              _createElementVNode("path", {
                                d: "M0 0L10 5L0 10Z",
                                fill: stroke
                              }, null, 8 /* PROPS */, _hoisted_23)
                            ], 8 /* PROPS */, _hoisted_22)
                          }), 64 /* STABLE_FRAGMENT */))
                        ]),
                        _createElementVNode("g", {
                          id: "zoom",
                          transform: transform.value
                        }, [
                          (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(lines.value, (edge) => {
                            return (_openBlock(), _createElementBlock("g", {
                              key: edge.source+edge.relation+edge.target
                            }, [
                              _createElementVNode("path", {
                                "data-source": edge.source,
                                "data-target": edge.target,
                                d: edge.d,
                                stroke: strokes[edge.style],
                                "stroke-width": "2",
                                fill: "none",
                                "stroke-dasharray": edge.style===1?'6 4':null,
                                "marker-end": 'url(#arr'+edge.style+')'
                              }, null, 8 /* PROPS */, _hoisted_25),
                              (!instance.value)
                                ? (_openBlock(), _createElementBlock("text", {
                                    key: 0,
                                    class: "edge",
                                    "text-anchor": "middle",
                                    x: edge.tx,
                                    y: edge.ty+4
                                  }, _toDisplayString(edge.relation), 9 /* TEXT, PROPS */, _hoisted_26))
                                : _createCommentVNode("v-if", true)
                            ]))
                          }), 128 /* KEYED_FRAGMENT */)),
                          (instance.value)
                            ? (_openBlock(true), _createElementBlock(_Fragment, { key: 0 }, _renderList(points.value, ([key, point]) => {
                                return (_openBlock(), _createElementBlock("foreignObject", {
                                  key: key,
                                  "data-node": key,
                                  class: _normalizeClass({moving:moving.value===key}),
                                  x: point.x-113,
                                  y: point.y-67,
                                  width: "226",
                                  height: "134"
                                }, [
                                  _createElementVNode("div", {
                                    class: _normalizeClass(["inode", {chosen:selected.value===key,ancestor:paths.value.has(key)}]),
                                    style: _normalizeStyle({'--tone':color(byKey.value.get(key).kind)})
                                  }, [
                                    _createElementVNode("button", {
                                      class: "inspect",
                                      title: key,
                                      "aria-label": key,
                                      onClick: $event => (selectCard($event, byKey.value.get(key))),
                                      onDblclick: _cache[11] || (_cache[11] = $event => (detailsOpen.value = true))
                                    }, [
                                      _createElementVNode("div", _hoisted_29, [
                                        _createElementVNode("b", null, _toDisplayString(label(byKey.value.get(key).kind)), 1 /* TEXT */),
                                        _createElementVNode("span", {
                                          class: _normalizeClass(byKey.value.get(key).status)
                                        }, _toDisplayString(byKey.value.get(key).status || (byKey.value.get(key).kind==='report'?'HTML':'—')), 3 /* TEXT, CLASS */)
                                      ]),
                                      _createElementVNode("strong", null, _toDisplayString(byKey.value.get(key).id), 1 /* TEXT */),
                                      _createElementVNode("div", _hoisted_30, _toDisplayString(byKey.value.get(key).kind==='run' ? parent(key)?.id+' · ' : '') + _toDisplayString(byKey.value.get(key).title), 1 /* TEXT */)
                                    ], 40 /* PROPS, NEED_HYDRATION */, _hoisted_28),
                                    _createElementVNode("div", _hoisted_31, [
                                      (kids(key).length)
                                        ? (_openBlock(), _createElementBlock("button", {
                                            key: 0,
                                            "aria-expanded": open.value.has(key),
                                            onClick: $event => (branch(byKey.value.get(key),open.value))
                                          }, _toDisplayString(open.value.has(key) ? '− 收起' : '＋ 展开') + " " + _toDisplayString(kids(key).length) + " " + _toDisplayString(label(byKey.value.get(kids(key)[0]).kind)), 9 /* TEXT, PROPS */, _hoisted_32))
                                        : _createCommentVNode("v-if", true),
                                      (hasReport(key))
                                        ? (_openBlock(), _createElementBlock("button", {
                                            key: 1,
                                            "aria-expanded": reports.value.has(key),
                                            onClick: $event => (branch(byKey.value.get(key),reports.value))
                                          }, _toDisplayString(reports.value.has(key) ? '−' : '＋') + " Report ", 9 /* TEXT, PROPS */, _hoisted_33))
                                        : _createCommentVNode("v-if", true),
                                      (!kids(key).length && !hasReport(key))
                                        ? (_openBlock(), _createElementBlock("button", {
                                            key: 2,
                                            onClick: $event => (selectCard($event, byKey.value.get(key))),
                                            onDblclick: _cache[12] || (_cache[12] = $event => (detailsOpen.value = true))
                                          }, _toDisplayString(byKey.value.get(key).current ? '★ 当前结果' : '查看详情 →'), 41 /* TEXT, PROPS, NEED_HYDRATION */, _hoisted_34))
                                        : _createCommentVNode("v-if", true)
                                    ])
                                  ], 6 /* CLASS, STYLE */)
                                ], 10 /* CLASS, PROPS */, _hoisted_27))
                              }), 128 /* KEYED_FRAGMENT */))
                            : (_openBlock(true), _createElementBlock(_Fragment, { key: 1 }, _renderList(terms.value, (t) => {
                                return (_openBlock(), _createElementBlock("foreignObject", {
                                  key: t.id,
                                  x: points.value.get(t.id).x-109,
                                  y: points.value.get(t.id).y-42,
                                  width: "218",
                                  height: "84"
                                }, [
                                  _createElementVNode("button", {
                                    class: _normalizeClass(["schema-card", {sel:kind.value===t.id}]),
                                    style: _normalizeStyle({'--tone':color(t.id)}),
                                    onClick: $event => (selectCard($event, t)),
                                    onDblclick: _cache[13] || (_cache[13] = $event => (detailsOpen.value = true)),
                                    "aria-label": label(t.id)
                                  }, [
                                    _createElementVNode("span", null, _toDisplayString(label(t.id)), 1 /* TEXT */),
                                    _createElementVNode("strong", null, _toDisplayString(t.label), 1 /* TEXT */),
                                    _createElementVNode("small", null, [
                                      _createElementVNode("span", null, _toDisplayString(t.name), 1 /* TEXT */),
                                      _cache[23] || (_cache[23] = _createTextVNode()),
                                      _createElementVNode("b", null, _toDisplayString(records(t.id).length), 1 /* TEXT */)
                                    ])
                                  ], 46 /* CLASS, STYLE, PROPS, NEED_HYDRATION */, _hoisted_36)
                                ], 8 /* PROPS */, _hoisted_35))
                              }), 128 /* KEYED_FRAGMENT */))
                        ], 8 /* PROPS */, _hoisted_24)
                      ], 42 /* CLASS, PROPS, NEED_HYDRATION */, _hoisted_21)),
                  _createElementVNode("div", _hoisted_37, [
                    _cache[24] || (_cache[24] = _createElementVNode("b", null, [
                      _createElementVNode("i"),
                      _createTextVNode("归属")
                    ], -1 /* CACHED */)),
                    _cache[25] || (_cache[25] = _createElementVNode("b", null, [
                      _createElementVNode("i", { class: "ref" }),
                      _createTextVNode("汇报引用")
                    ], -1 /* CACHED */)),
                    _createTextVNode(" " + _toDisplayString(instance.value ? '拖动卡片移动节点 · 拖动空白处平移 · 滚轮缩放' : '拖动画布平移'), 1 /* TEXT */)
                  ])
                ], 2 /* CLASS */),
                (detailsOpen.value && term.value)
                  ? (_openBlock(), _createElementBlock("aside", {
                      key: 0,
                      ref_key: "panel",
                      ref: panel
                    }, [
                      _createElementVNode("button", {
                        class: "close-details",
                        "aria-label": "关闭详情",
                        title: "关闭详情",
                        onClick: _cache[16] || (_cache[16] = $event => (detailsOpen.value = false))
                      }, "×"),
                      _createElementVNode("span", {
                        class: "tag",
                        style: _normalizeStyle({'--c':color(kind.value)})
                      }, _toDisplayString(label(kind.value)), 5 /* TEXT, STYLE */),
                      _cache[31] || (_cache[31] = _createTextVNode()),
                      _createElementVNode("small", null, _toDisplayString(term.value.name), 1 /* TEXT */),
                      (!instance.value)
                        ? (_openBlock(), _createElementBlock(_Fragment, { key: 0 }, [
                            _createElementVNode("h2", null, _toDisplayString(term.value.label), 1 /* TEXT */),
                            _createElementVNode("p", null, _toDisplayString(term.value.description), 1 /* TEXT */),
                            _cache[26] || (_cache[26] = _createElementVNode("div", { class: "key" }, "属性", -1 /* CACHED */)),
                            _createElementVNode("div", _hoisted_38, _toDisplayString(term.value.attributes.join(' · ')), 1 /* TEXT */),
                            _createElementVNode("button", {
                              class: "primary",
                              onClick: _cache[17] || (_cache[17] = $event => (switchView(true)))
                            }, "查看 " + _toDisplayString(records(kind.value).length) + " 条实例 →", 1 /* TEXT */)
                          ], 64 /* STABLE_FRAGMENT */))
                        : (current.value)
                          ? (_openBlock(), _createElementBlock(_Fragment, { key: 1 }, [
                              _createElementVNode("h2", null, _toDisplayString(current.value.id) + _toDisplayString(current.value.title ? ' · '+current.value.title : ''), 1 /* TEXT */),
                              (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(chain(current.value.key), (node, index) => {
                                return (_openBlock(), _createElementBlock(_Fragment, {
                                  key: node.key
                                }, [
                                  _createTextVNode(_toDisplayString(index ? ' / ' : ''), 1 /* TEXT */),
                                  _createElementVNode("button", {
                                    class: "link mono",
                                    onClick: $event => (pick(node))
                                  }, _toDisplayString(node.id), 9 /* TEXT, PROPS */, _hoisted_39)
                                ], 64 /* STABLE_FRAGMENT */))
                              }), 128 /* KEYED_FRAGMENT */)),
                              _createElementVNode("p", null, _toDisplayString(current.value.status) + " " + _toDisplayString(current.value.current ? '★ Current' : ''), 1 /* TEXT */),
                              (summaryLabels[kind.value])
                                ? (_openBlock(), _createElementBlock(_Fragment, { key: 0 }, [
                                    _createElementVNode("div", _hoisted_40, _toDisplayString(summaryLabels[kind.value]), 1 /* TEXT */),
                                    _createElementVNode("div", _hoisted_41, _toDisplayString(current.value.summary || '—'), 1 /* TEXT */)
                                  ], 64 /* STABLE_FRAGMENT */))
                                : _createCommentVNode("v-if", true),
                              (current.value.doc_path && !current.value.doc_path.endsWith('provenance.json'))
                                ? (_openBlock(), _createElementBlock(_Fragment, { key: 1 }, [
                                    _cache[28] || (_cache[28] = _createElementVNode("div", { class: "key" }, "来源文档", -1 /* CACHED */)),
                                    _createElementVNode("a", {
                                      class: "source-link",
                                      href: documentUrl(current.value),
                                      target: "_blank",
                                      rel: "noopener noreferrer"
                                    }, [
                                      _createElementVNode("code", null, _toDisplayString(current.value.doc_path) + _toDisplayString(current.value.source_line ? ' · L'+current.value.source_line : ''), 1 /* TEXT */),
                                      _cache[27] || (_cache[27] = _createTextVNode(" ↗ ", -1 /* CACHED */))
                                    ], 8 /* PROPS */, _hoisted_42)
                                  ], 64 /* STABLE_FRAGMENT */))
                                : _createCommentVNode("v-if", true),
                              (current.value.data_path)
                                ? (_openBlock(), _createElementBlock(_Fragment, { key: 2 }, [
                                    _cache[29] || (_cache[29] = _createElementVNode("div", { class: "key" }, "数据目录", -1 /* CACHED */)),
                                    _createElementVNode("code", null, _toDisplayString(current.value.data_path), 1 /* TEXT */),
                                    (kind.value==='run')
                                      ? (_openBlock(), _createElementBlock("p", _hoisted_43, "inputs/　outputs/　logs/"))
                                      : _createCommentVNode("v-if", true)
                                  ], 64 /* STABLE_FRAGMENT */))
                                : _createCommentVNode("v-if", true),
                              _createElementVNode("div", null, [
                                _createElementVNode("button", {
                                  class: "link",
                                  onClick: _cache[18] || (_cache[18] = $event => (switchView(false)))
                                }, "查看本体定义")
                              ])
                            ], 64 /* STABLE_FRAGMENT */))
                          : (_openBlock(), _createElementBlock(_Fragment, { key: 2 }, [
                              _createElementVNode("h2", null, _toDisplayString(term.value.label) + " · 0 条", 1 /* TEXT */),
                              _createElementVNode("button", {
                                class: "primary",
                                onClick: _cache[19] || (_cache[19] = $event => (switchView(false)))
                              }, "查看本体定义")
                            ], 64 /* STABLE_FRAGMENT */)),
                      _cache[32] || (_cache[32] = _createElementVNode("hr", null, null, -1 /* CACHED */)),
                      _cache[33] || (_cache[33] = _createElementVNode("h3", null, "直接关系", -1 /* CACHED */)),
                      (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(related.value, (row) => {
                        return (_openBlock(), _createElementBlock("button", {
                          key: row.text+(row.item.key || row.item.id),
                          class: "item",
                          onClick: $event => (pick(row.item))
                        }, [
                          _createElementVNode("span", {
                            class: "tag",
                            style: _normalizeStyle({'--c':color(row.item.kind || row.item.id)})
                          }, _toDisplayString(label(row.item.kind || row.item.id)), 5 /* TEXT, STYLE */),
                          _createTextVNode(" " + _toDisplayString(instance.value ? row.item.id : '') + " " + _toDisplayString(row.item.title || row.item.label) + " ", 1 /* TEXT */),
                          _createElementVNode("small", null, _toDisplayString(row.text) + " " + _toDisplayString(row.item.key), 1 /* TEXT */)
                        ], 8 /* PROPS */, _hoisted_44))
                      }), 128 /* KEYED_FRAGMENT */)),
                      (!related.value.length)
                        ? (_openBlock(), _createElementBlock("small", _hoisted_45, "没有直接关系"))
                        : _createCommentVNode("v-if", true),
                      (instance.value && records(kind.value).length>1)
                        ? (_openBlock(), _createElementBlock(_Fragment, { key: 4 }, [
                            _cache[30] || (_cache[30] = _createElementVNode("hr", null, null, -1 /* CACHED */)),
                            _createElementVNode("h3", null, "同类实例 · " + _toDisplayString(records(kind.value).length), 1 /* TEXT */),
                            (_openBlock(true), _createElementBlock(_Fragment, null, _renderList(records(kind.value), (item) => {
                              return (_openBlock(), _createElementBlock("button", {
                                key: item.key,
                                class: _normalizeClass(["item", {sel:selected.value===item.key}]),
                                onClick: $event => (pick(item))
                              }, [
                                _createTextVNode(_toDisplayString(item.id) + " " + _toDisplayString(item.title) + " " + _toDisplayString(item.current ? '★' : '') + " ", 1 /* TEXT */),
                                _createElementVNode("small", null, _toDisplayString(item.status) + " · " + _toDisplayString(item.key), 1 /* TEXT */)
                              ], 10 /* CLASS, PROPS */, _hoisted_46))
                            }), 128 /* KEYED_FRAGMENT */))
                          ], 64 /* STABLE_FRAGMENT */))
                        : _createCommentVNode("v-if", true)
                    ], 512 /* NEED_PATCH */))
                  : _createCommentVNode("v-if", true)
              ], 2 /* CLASS */))
    ])
  ], 64 /* STABLE_FRAGMENT */))
}
}

}
createApp(App).mount("body")
