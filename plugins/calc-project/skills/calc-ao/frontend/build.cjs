// Run with Node after installing vue@3.5.29 and @vue/compiler-sfc@3.5.29.
// Only the compiled JS, CSS and HTML are needed by the local service.
const fs = require('node:fs')
const {parse, compileScript} = require('@vue/compiler-sfc')
process.chdir(__dirname)
const {descriptor, errors} = parse(fs.readFileSync('App.vue', 'utf8'), {filename:'App.vue'})
if (errors.length) throw errors[0]
const script = compileScript(descriptor, {id:'ao-lite', inlineTemplate:true, templateOptions:{isProd:true}})
const source = script.content.replaceAll("from 'vue'", "from './vue.js'").replaceAll('from "vue"', 'from "./vue.js"')
fs.writeFileSync('app.js', "import {createApp} from './vue.js'\n" +
  source.replace('export default ', 'const App = ') + '\ncreateApp(App).mount("body")\n')
fs.copyFileSync(require.resolve('vue/dist/vue.runtime.esm-browser.prod.js'), 'vue.js')
fs.copyFileSync(require.resolve('vue/package.json').replace('package.json', 'LICENSE'), 'VUE-LICENSE.txt')
