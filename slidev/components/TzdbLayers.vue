<script setup lang="ts">
// Graphe de dépendances de tzdata : en haut la source (IANA), puis des « grappes » qui en dépendent,
// puis d'autres grappes qui dépendent des précédentes.
// Les VERSIONS ne sont pas ici : elles sont dans ../data/tzdb-versions.json (relevé par tools/tzdb/probe.py,
// procédure complète dans tools/tzdb/README.md et dans le skill update-tzdb-slide).
// Ici : uniquement la mise en page, les libellés et la logique de couleur. Un clic par grappe (avec le trait qui la relie à sa source), dans
// l'ordre : distributions, ce qui lit le système, images ; autres systèmes ; copies embarquées, via Intl ;
// bibliothèques, via PyPI ; clic 9 = comparaison des versions à 2026f ; clic 10 = couleurs des badges (élément `.question` vide).
import data from '../data/tzdb-versions.json'

const LATEST = data.meta.latest
const LATE_SINCE = data.meta.late_since // la release précédente : « en retard mais acceptable » à partir d'ici
const v = (key: string): string => (data.versions as Record<string, string>)[key]
// Numéro de version du paquet de la bibliothèque (champ « libs » du JSON)
// Version du logiciel réellement testé par la sonde (champ « tested » du JSON), tronquée à `n` composants :
// les libellés viennent de là, pour qu'ils ne puissent pas diverger de ce qui a été lancé
const t = (key: string, n = 99): string => ((data.tested as Record<string, string>)[key] ?? '?').split('.').slice(0, n).join('.')
const pkg = (key: string): string => (data.libs as Record<string, string>)[key]
// Mini pastilles de langage des bibliothèques
const LANGS: Record<string, string> = { py: 'py', js: 'js', java: 'jv', net: '.n', go: 'go', rs: 'rs', rb: 'rb', php: 'ph', ex: 'ex' }
const ROW = 19 // hauteur d'une ligne d'une grappe (px)
const HEAD = 30 // titre + marges

type Item = { key?: string; name: string; note?: string; lang?: string; pkg?: string; version?: string }
type Cluster = { id: string; click: number; x: number; y: number; w: number; title: string; items: Item[] }

const clusters: Cluster[] = [
  {
    id: 'distros', click: 1, x: 0, y: 95, w: 175, title: 'Distributions',
    items: [
      { name: `Debian ${t('debian12')}`, note: 'security', version: v('debian12') },
      { name: `Ubuntu ${t('ubuntu2204')}`, version: v('ubuntu2204') },
      { name: `Ubuntu ${t('ubuntu2404')}`, version: v('ubuntu2404') },
      { name: `Ubuntu ${t('ubuntu2604')}`, version: v('ubuntu2604') },
      { name: `Fedora ${t('fedora')}`, version: v('fedora') },
      { name: `Alpine ${t('alpine322', 2)}`, version: v('alpine322') },
      { name: 'Arch', note: 'rolling', version: v('arch') },
    ],
  },
  {
    id: 'autres', click: 4, x: 180, y: 95, w: 212, title: 'Autres systèmes',
    items: [
      { name: 'Windows 11', note: 'KB5132061', version: v('windows11') },
      { name: 'Android', note: 'com.android.tzdata', version: v('android') },
    ],
  },
  {
    id: 'node', click: 5, x: 397, y: 95, w: 148, title: 'Node (ICU)',
    items: [
      { name: `Node ${t('node20', 1)}`, note: 'EOL', version: v('node20') },
      { name: `Node ${t('node22', 1)}`, version: v('node22') },
      { name: `Node ${t('node24', 1)}`, version: v('node24') },
      { name: `Node ${t('node26', 1)}`, version: v('node26') },
      { name: `Node ${t('node27', 1)}`, note: 'alpha', version: v('node27') },
    ],
  },
  {
    id: 'copies', click: 7, x: 550, y: 95, w: 207, title: 'Autres copies embarquées',
    items: [
      { name: `JVM ${t('jvm17', 1)}`, note: 'tzdb.dat', version: v('jvm17') },
      { name: `Go ${t('go127', 2)}`, note: 'zoneinfo.zip', version: v('go127') },
      { name: `Go ${t('go127_bin', 2)}`, note: 'binaire', version: v('go127_bin') },
      { name: 'PostgreSQL 18', note: 'par défaut', version: v('postgres18') },
      { name: `PHP ${t('php83', 2)}`, note: 'EOL (hors sécu)', version: v('php83') },
      { name: `PHP ${t('php84', 2)}`, version: v('php84') },
      { name: `PHP ${t('php85', 2)}`, version: v('php85') },
      { name: `PHP ${t('php86', 2)}`, version: v('php86') },
    ],
  },
  {
    id: 'libs', click: 8, x: 762, y: 95, w: 229, title: 'Bibliothèques',
    items: [
      { name: 'tzdata', lang: 'py', pkg: pkg('lib_py_tzdata'), version: v('lib_py_tzdata') },
      { name: 'pytz', lang: 'py', pkg: pkg('lib_py_pytz'), version: v('lib_py_pytz') },
      { name: 'moment-timezone', lang: 'js', pkg: pkg('lib_js_moment'), version: v('lib_js_moment') },
      { name: 'Joda-Time', lang: 'java', pkg: pkg('lib_java_joda'), version: v('lib_java_joda') },
      { name: 'ICU4J', lang: 'java', pkg: pkg('lib_java_icu4j'), version: v('lib_java_icu4j') },
      { name: 'NodaTime', lang: 'net', pkg: pkg('lib_net_nodatime'), version: v('lib_net_nodatime') },
      { name: 'chrono-tz', lang: 'rs', pkg: pkg('lib_rs_chrono_tz'), version: v('lib_rs_chrono_tz') },
      { name: 'jiff-tzdb', lang: 'rs', pkg: pkg('lib_rs_jiff_tzdb'), version: v('lib_rs_jiff_tzdb') },
      { name: 'tzinfo-data', lang: 'rb', pkg: pkg('lib_rb_tzinfo_data'), version: v('lib_rb_tzinfo_data') },
      { name: 'tzdata', lang: 'ex', note: '(MAJ auto)', pkg: pkg('lib_ex_tzdata'), version: v('lib_ex_tzdata') },
    ],
  },
  {
    id: 'systeme', click: 2, x: 0, y: 275, w: 215, title: 'Lisent le système',
    items: [
      { name: 'glibc', note: 'localtime(), date' },
      { name: 'PostgreSQL', note: '--with-system-tzdata' },
      { name: 'MySQL' },
      { name: 'Python', note: 'zoneinfo' },
      { name: '.NET', note: 'TimeZoneInfo' },
      { name: 'Go', note: 'time.LoadLocation' },
      { name: 'Ruby', note: 'tzinfo' },
      { name: 'Rust', note: 'jiff' },
      { name: 'C++', note: 'libstdc++' },
    ],
  },
  {
    id: 'images', click: 3, x: 225, y: 275, w: 190, title: 'Images de conteneurs',
    items: [
      { name: `python:${t('img_python315', 2)}`, version: v('img_python315') },
      { name: `node:${t('img_node26', 1)}`, version: v('img_node26') },
      { name: `golang:${t('img_golang127', 2)}`, version: v('img_golang127') },
      { name: `postgres:${t('img_postgres19', 1)}`, version: v('img_postgres19') },
      { name: `mysql:${t('img_mysql97', 2)}`, version: v('img_mysql97') },
      { name: `mariadb:${t('img_mariadb123', 2)}`, version: v('img_mariadb123') },
      { name: `ubuntu:${t('img_ubuntu2604', 2)}`, version: v('img_ubuntu2604') },
      { name: `alpine:${t('img_alpine324', 2)}`, version: v('img_alpine324') },
    ],
  },
  {
    id: 'intl', click: 6, x: 425, y: 285, w: 215, title: 'Via Intl (ICU de Node)',
    items: [{ name: 'luxon', lang: 'js' }, { name: 'date-fns-tz', lang: 'js' }, { name: 'polyfill Temporal', lang: 'js' }],
  },
  {
    id: 'pypi', click: 9, x: 751, y: 345, w: 240, title: 'Via le paquet tzdata',
    items: [{ name: 'python-dateutil 3', lang: 'py' }, { name: 'arrow', lang: 'py' }, { name: 'pendulum', lang: 'py' }],
  },
]

const height = (c: Cluster) => HEAD + c.items.length * ROW
const byId = Object.fromEntries(clusters.map((c) => [c.id, c]))
const center = (c: Cluster) => c.x + c.w / 2

// Source en haut
const source = { x: 375, y: 0, w: 240, h: 50 }

type Edge = { click: number; x1: number; y1: number; x2: number; y2: number }
const edges: Edge[] = []
for (const id of ['distros', 'autres', 'node', 'copies', 'libs']) {
  const c = byId[id]
  edges.push({ click: c.click, x1: source.x + source.w / 2, y1: source.y + source.h, x2: center(c), y2: c.y })
}
for (const [from, to] of [['distros', 'systeme'], ['distros', 'images'], ['node', 'intl'], ['libs', 'pypi']]) {
  const a = byId[from]
  const b = byId[to]
  edges.push({ click: b.click, x1: center(a), y1: a.y + height(a), x2: center(b), y2: b.y })
}
const path = (e: Edge) => {
  const dy = (e.y2 - e.y1) / 2
  return `M ${e.x1} ${e.y1} C ${e.x1} ${e.y1 + dy}, ${e.x2} ${e.y2 - dy}, ${e.x2} ${e.y2}`
}

// Niveau d'un badge par rapport à LATEST ; les couleurs ne s'appliquent qu'une fois l'élément final (clic 10)
// révélé (voir le CSS : `.question` sans la classe `slidev-vclick-hidden`) ; les badges à jour (`ok`) se colorent en même
// temps que les autres (la source aussi)
function level(version?: string): string {
  if (!version) return ''
  if (version === 'n/d') return 'nd'
  if (version.startsWith('≈')) version = version.slice(1)
  if (version === LATEST) return 'ok'
  if (version === '∅') return 'none'
  return version < LATE_SINCE ? 'old' : 'late'
}
</script>

<template>
  <div class="tzdb-wrap">
  <div class="tzdb-graph">
    <svg class="edges" viewBox="0 0 991 500">
      <path
        v-for="(e, i) in edges"
        :key="i"
        v-click="e.click"
        :d="path(e)"
        fill="none"
        stroke="#64748b"
        stroke-width="2"
      />
    </svg>

    <div class="cluster source" :style="{ left: source.x + 'px', top: source.y + 'px', width: source.w + 'px', height: source.h + 'px' }">
      <div class="title">tz (IANA)</div>
      <div class="item"><span>dépôt eggert/tz</span><span class="version">{{ LATEST }}</span></div>
    </div>

    <div
      v-for="c in clusters"
      :key="c.id"
      v-click="c.click"
      class="cluster"
      :style="{ left: c.x + 'px', top: c.y + 'px', width: c.w + 'px', height: height(c) + 'px' }"
    >
      <div class="title">{{ c.title }}</div>
      <div v-for="it in c.items" :key="it.name" class="item">
        <span><span v-if="it.lang" class="lang" :class="`l-${it.lang}`">{{ LANGS[it.lang] }}</span>{{ it.name }}<span v-if="it.pkg" class="pkg"> {{ it.pkg }}</span><span v-if="it.note" class="note"> {{ it.note }}</span></span>
        <span v-if="it.version" class="version" :class="level(it.version)">{{ it.version }}</span>
      </div>
    </div>

    <!-- Sticker : jiff 1.0.0 (sortie le 17/11/2026), à côté de la ligne jiff-tzdb (même clic que « Bibliothèques ») -->
    <div v-click="8" class="jiff-sticker">
      <img src="/images/ferris-rust-crab.svg" alt="Ferris, le crabe de Rust" />
      <span class="badge">jiff 1.0.0</span>
    </div>

    <!-- Élément vide : pas de texte, mais il fait le clic 10, qui déclenche les couleurs des badges (voir le CSS) -->
    <div v-click="10" class="question"></div>
  </div>
  </div>
</template>

<style scoped>
.tzdb-wrap {
  width: 846px;
  height: 427px;
  margin: 0 auto;
}
.tzdb-graph {
  position: relative;
  width: 991px;
  height: 500px;
  transform: scale(0.854);
  transform-origin: top left;
}
.edges {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  overflow: visible;
}
.cluster {
  position: absolute;
  padding: 0.25rem 0.5rem;
  border: 1px solid #cbd5e1;
  border-radius: 8px;
  background: #f1f5f9;
  color: #0f172a;
  box-sizing: border-box;
}
.cluster.source {
  border: 2px solid #22c55e;
}
.title {
  font-size: 0.7rem;
  font-weight: bold;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  opacity: 0.65;
  line-height: 1.3rem;
}
.item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 19px;
  font-size: 0.78rem;
  white-space: nowrap;
}
.lang {
  display: inline-block;
  width: 15px;
  margin-right: 0.3rem;
  border-radius: 4px;
  font-family: ui-monospace, 'Fira Code', monospace;
  font-size: 0.58rem;
  font-weight: bold;
  line-height: 14px;
  text-align: center;
  color: white;
  vertical-align: 1px;
}
.lang.l-py { background: #3776ab; }
.lang.l-js { background: #f7df1e; color: #1f2937; }
.lang.l-java { background: #e76f00; }
.lang.l-net { background: #512bd4; }
.lang.l-go { background: #00add8; }
.lang.l-rs { background: #b7410e; }
.lang.l-rb { background: #cc342d; }
.lang.l-php { background: #777bb4; }
.lang.l-ex { background: #6e4a7e; }
.pkg {
  margin-left: 0.2rem;
  font-family: ui-monospace, 'Fira Code', monospace;
  font-size: 0.62rem;
  opacity: 0.7;
}
.note {
  margin-left: 0.3rem;
  font-size: 0.62rem;
  opacity: 0.7;
}
.version {
  margin-left: 0.25rem;
  padding: 0 0.4rem;
  border-radius: 999px;
  font-family: ui-monospace, 'Fira Code', monospace;
  font-size: 0.72rem;
  font-weight: bold;
  background: #e2e8f0;
}
.tzdb-graph:has(.question:not(.slidev-vclick-hidden)) .source .version,
.tzdb-graph:has(.question:not(.slidev-vclick-hidden)) .version.ok {
  background: #bbf7d0;
}
.tzdb-graph:has(.question:not(.slidev-vclick-hidden)) .version.late {
  background: #fed7aa;
}
.tzdb-graph:has(.question:not(.slidev-vclick-hidden)) .version.old,
.tzdb-graph:has(.question:not(.slidev-vclick-hidden)) .version.none {
  background: #fecaca;
}
.jiff-sticker {
  position: absolute;
  left: 650px;
  top: 277px;
  width: 112px;
  transform: rotate(-8deg);
  pointer-events: none;
  filter: drop-shadow(0 2px 3px rgba(0, 0, 0, 0.35));
}
.jiff-sticker img {
  display: block;
  width: 100%;
  margin: 0;
}
.jiff-sticker .badge {
  position: absolute;
  left: 50%;
  bottom: -14px;
  transform: translateX(-50%);
  padding: 0.05rem 0.5rem;
  border: 2px solid white;
  border-radius: 999px;
  background: #b7410e;
  color: white;
  font-size: 0.85rem;
  font-weight: 800;
  letter-spacing: 0.02em;
  white-space: nowrap;
}
.question {
  position: absolute;
  left: 0;
  right: 0;
  top: 468px;
  text-align: center;
  font-size: 1.25rem;
  font-weight: bold;
}
</style>
