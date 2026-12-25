<script setup>
import { computed, nextTick, onMounted, ref, shallowRef } from 'vue'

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
const spacing = 1.2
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
</script>

<template>
  <header>
    <svg viewBox="0 0 32 32" aria-hidden="true">
      <path d="M6 23L16 6 26 23Z" stroke="#82e4ca" stroke-width="2" fill="none"/>
      <g fill="#82e4ca">
        <circle cx="6" cy="23" r="4"/><circle cx="16" cy="6" r="4"/><circle cx="26" cy="23" r="4"/>
      </g>
    </svg>
    <strong>AO Lite</strong>
    <select id="project" aria-label="项目" :value="project" :disabled="loading || !projects.length"
            @change="load($event.target.value)">
      <option v-for="entry in projects" :key="entry.id" :value="entry.id">{{ entry.title }}</option>
    </select>
    <span class="push">科研关系图谱 · 本地项目</span>
  </header>

  <nav v-if="snapshot">
    <div class="tabs">
      <button id="schema" :class="{on: !instance}" @click="switchView(false)">本体视图 Schema</button>
      <button id="instances" :class="{on: instance}" @click="switchView(true)">实例视图 Instance</button>
    </div>
    <button id="back" :disabled="!history.length" @click="back">↶ 返回</button>
    <div class="push search">
      <input id="search" v-model="search" placeholder="搜索术语、编号或标题" aria-label="搜索"
             @keydown.esc="search = ''" @keydown.enter="results.length && pick(results[0])">
      <div id="results" v-if="search.trim()">
        <button v-for="item in results" :key="item.key || item.id" class="item" @click="pick(item)">
          <span class="tag" :style="{'--c':color(item.kind || item.id)}">{{label(item.kind || item.id)}}</span>
          {{instance ? item.id : ''}} {{item.title || item.label}} {{item.current ? '★' : ''}}
          <small>{{item.key || item.name}}</small>
        </button>
        <small v-if="!results.length">没有匹配项</small>
      </div>
    </div>
  </nav>

  <main>
    <div v-if="loading" class="empty">正在读取项目…</div>
    <div v-else-if="error" class="empty error" role="alert">{{error}}</div>
    <div v-else-if="!snapshot" class="empty">当前项目列表为空。请在调用项目中告诉智能体要添加哪个项目，然后刷新页面。</div>
    <div v-else class="layout" :class="{withDetails:detailsOpen && term}">
      <section class="canvas" :class="instance ? 'workspace' : 'schema'">
        <div class="row" :class="{toolbar:instance}">
          <template v-if="instance">
            <button class="more" :disabled="!canExpand" @click="layer('next')">＋ 展开一层</button>
            <button :disabled="!nodes.length" @click="layer('collapse')">收起全部</button>
            <button @click="offsets.clear(); fit()">重置布局</button>
            <button class="push" :disabled="!current" @click="center">定位选中</button>
          </template>
          <template v-else>
            <strong>科研本体</strong>
            <span class="hint">{{terms.length}} 个术语 · {{snapshot.ontology.relations.length}} 类关系</span>
          </template>
          <button :class="{push:!instance}" aria-label="缩小" @click="zoom(.82)">−</button>
          <button @click="fit">适配</button>
          <button aria-label="放大" @click="zoom(1.22)">＋</button>
        </div>
        <div class="summary row" v-if="instance">
          <button v-for="t in terms" :key="t.id" :class="{sel:kind===t.id}" @click="switchView(true,t.id)">
            {{label(t.id)}} <b>{{records(t.id).length}}</b>
          </button>
          <small class="push">已显示 {{visible.size}} / {{nodes.length}}</small>
        </div>
        <div v-if="instance && !nodes.length" class="empty">当前项目 · 0 条实例</div>
        <svg v-else ref="map" class="map" :class="{forest:instance}"
             :viewBox="'0 0 '+layout.width+' '+layout.height"
             @pointerdown="startDrag" @pointermove="move" @pointerup="stop"
             @pointercancel="stop" @lostpointercapture="stop"
             @pointerleave="!map.hasPointerCapture($event.pointerId) && stop($event)"
             @wheel.prevent="!drag && zoom($event.deltaY > 0 ? .9 : 1.1)">
          <defs>
            <marker v-for="(stroke,i) in strokes" :id="'arr'+i" :key="i" viewBox="0 0 10 10"
                    refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto">
              <path d="M0 0L10 5L0 10Z" :fill="stroke"/>
            </marker>
          </defs>
          <g id="zoom" :transform="transform">
            <g v-for="edge in lines" :key="edge.source+edge.relation+edge.target">
              <path :data-source="edge.source" :data-target="edge.target" :d="edge.d"
                    :stroke="strokes[edge.style]" stroke-width="2" fill="none"
                    :stroke-dasharray="edge.style===1?'6 4':null" :marker-end="'url(#arr'+edge.style+')'"/>
              <text v-if="!instance" class="edge" text-anchor="middle" :x="edge.tx" :y="edge.ty+4">{{edge.relation}}</text>
            </g>
            <template v-if="instance">
              <foreignObject v-for="[key, point] in points" :key="key" :data-node="key"
                             :class="{moving:moving===key}" :x="point.x-113" :y="point.y-67" width="226" height="134">
                <div class="inode" :class="{chosen:selected===key,ancestor:paths.has(key)}"
                     :style="{'--tone':color(byKey.get(key).kind)}">
                  <button class="inspect" :title="key" :aria-label="key" @click="selectCard($event, byKey.get(key))" @dblclick="detailsOpen = true">
                    <div class="itop">
                      <b>{{label(byKey.get(key).kind)}}</b>
                      <span :class="byKey.get(key).status">{{byKey.get(key).status || (byKey.get(key).kind==='report'?'HTML':'—')}}</span>
                    </div>
                    <strong>{{byKey.get(key).id}}</strong>
                    <div class="caption">{{byKey.get(key).kind==='run' ? parent(key)?.id+' · ' : ''}}{{byKey.get(key).title}}</div>
                  </button>
                  <div class="acts">
                    <button v-if="kids(key).length" :aria-expanded="open.has(key)" @click="branch(byKey.get(key),open)">
                      {{open.has(key) ? '− 收起' : '＋ 展开'}} {{kids(key).length}} {{label(byKey.get(kids(key)[0]).kind)}}
                    </button>
                    <button v-if="hasReport(key)" :aria-expanded="reports.has(key)" @click="branch(byKey.get(key),reports)">
                      {{reports.has(key) ? '−' : '＋'}} Report
                    </button>
                    <button v-if="!kids(key).length && !hasReport(key)" @click="selectCard($event, byKey.get(key))" @dblclick="detailsOpen = true">
                      {{byKey.get(key).current ? '★ 当前结果' : '查看详情 →'}}
                    </button>
                  </div>
                </div>
              </foreignObject>
            </template>
            <template v-else>
              <foreignObject v-for="t in terms" :key="t.id" :x="points.get(t.id).x-109"
                             :y="points.get(t.id).y-42" width="218" height="84">
                <button class="schema-card" :class="{sel:kind===t.id}" :style="{'--tone':color(t.id)}"
                        @click="selectCard($event, t)" @dblclick="detailsOpen = true" :aria-label="label(t.id)">
                  <span>{{label(t.id)}}</span>
                  <strong>{{t.label}}</strong>
                  <small><span>{{t.name}}</span> <b>{{records(t.id).length}}</b></small>
                </button>
              </foreignObject>
            </template>
          </g>
        </svg>
        <div class="legend hint">
          <b><i></i>归属</b><b><i class="ref"></i>汇报引用</b>
          {{instance ? '拖动卡片移动节点 · 拖动空白处平移 · 滚轮缩放' : '拖动画布平移'}}
        </div>
      </section>

      <aside ref="panel" v-if="detailsOpen && term">
        <button class="close-details" aria-label="关闭详情" title="关闭详情" @click="detailsOpen = false">×</button>
        <span class="tag" :style="{'--c':color(kind)}">{{label(kind)}}</span> <small>{{term.name}}</small>
        <template v-if="!instance">
          <h2>{{term.label}}</h2>
          <p>{{term.description}}</p>
          <div class="key">属性</div>
          <div class="detail">{{term.attributes.join(' · ')}}</div>
          <button class="primary" @click="switchView(true)">查看 {{records(kind).length}} 条实例 →</button>
        </template>
        <template v-else-if="current">
          <h2>{{current.id}}{{current.title ? ' · '+current.title : ''}}</h2>
          <template v-for="(node,index) in chain(current.key)" :key="node.key">
            {{index ? ' / ' : ''}}<button class="link mono" @click="pick(node)">{{node.id}}</button>
          </template>
          <p>{{current.status}} {{current.current ? '★ Current' : ''}}</p>
          <template v-if="summaryLabels[kind]">
            <div class="key">{{summaryLabels[kind]}}</div>
            <div class="detail">{{current.summary || '—'}}</div>
          </template>
          <template v-if="current.doc_path && !current.doc_path.endsWith('provenance.json')">
            <div class="key">来源文档</div>
            <a class="source-link" :href="documentUrl(current)" target="_blank" rel="noopener noreferrer">
              <code>{{current.doc_path}}{{current.source_line ? ' · L'+current.source_line : ''}}</code> ↗
            </a>
          </template>
          <template v-if="current.data_path">
            <div class="key">数据目录</div>
            <code>{{current.data_path}}</code>
            <p v-if="kind==='run'" class="mono">inputs/　outputs/　logs/</p>
          </template>
          <div><button class="link" @click="switchView(false)">查看本体定义</button></div>
        </template>
        <template v-else>
          <h2>{{term.label}} · 0 条</h2>
          <button class="primary" @click="switchView(false)">查看本体定义</button>
        </template>
        <hr><h3>直接关系</h3>
        <button v-for="row in related" :key="row.text+(row.item.key || row.item.id)" class="item" @click="pick(row.item)">
          <span class="tag" :style="{'--c':color(row.item.kind || row.item.id)}">{{label(row.item.kind || row.item.id)}}</span>
          {{instance ? row.item.id : ''}} {{row.item.title || row.item.label}}
          <small>{{row.text}} {{row.item.key}}</small>
        </button>
        <small v-if="!related.length">没有直接关系</small>
        <template v-if="instance && records(kind).length>1">
          <hr><h3>同类实例 · {{records(kind).length}}</h3>
          <button v-for="item in records(kind)" :key="item.key" class="item" :class="{sel:selected===item.key}" @click="pick(item)">
            {{item.id}} {{item.title}} {{item.current ? '★' : ''}}
            <small>{{item.status}} · {{item.key}}</small>
          </button>
        </template>
      </aside>
    </div>
  </main>
</template>
