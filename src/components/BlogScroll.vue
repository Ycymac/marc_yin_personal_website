<template>
  <div class="archive">
    <header>
      <p>
        <span>{{ stats.articleCount }} {{ zh ? "篇文章" : "posts" }}</span>
        <span v-if="stats.totalViews != null">{{ number(stats.totalViews) }} {{ zh ? "阅读" : "views" }}</span>
        <span>{{ number(stats.totalDigg) }} {{ zh ? "获赞" : "likes" }}</span>
        <span v-if="stats.followers != null">{{ stats.followers }} {{ zh ? "粉丝" : "followers" }}</span>
      </p>
      <a :href="profileUrl" target="_blank" rel="noreferrer">{{ zh ? "前往 CSDN" : "Visit CSDN" }} <ArrowUpRight /></a>
    </header>
    <p v-if="!articles.length">{{ zh ? "暂时无法加载文章，请前往 CSDN 查看。" : "Visit CSDN to read the posts." }}</p>
    <div v-else class="roll" ref="roll">
      <div class="paper" aria-hidden="true"></div>
      <ol id="journal">
        <li v-for="post in posts" :key="post.id">
          <a :href="post.url" target="_blank" rel="noreferrer" class="entry">
            <div class="line">
              <span class="series" lang="zh">{{ post.series }}</span>
              <time :datetime="post.formatTime.replaceAll('.', '-')">{{ post.formatTime }}</time>
            </div>
            <h3 lang="zh"><Pin v-if="post.top" /><span>{{ post.heading }}</span><ArrowUpRight /></h3>
            <p v-if="post.description" class="summary" lang="zh">{{ post.description }}</p>
            <div class="line notes">
              <span lang="zh">{{ post.tags.slice(0, 3).join(" / ") }}</span>
              <span class="details">
                {{ post.diggCount }} {{ zh ? "赞" : "likes" }} ·
                {{ post.collectCount }} {{ zh ? "收藏" : "saves" }} ·
                {{ post.commentCount }} {{ zh ? "评论" : "comments" }}
              </span>
              <span>{{ number(post.viewCount) }} {{ zh ? "次阅读" : "views" }}</span>
            </div>
          </a>
        </li>
      </ol>
      <button v-if="articles.length > limit" type="button" aria-controls="journal" :aria-expanded="expanded" @click="toggle">
        {{ expanded ? (zh ? "收起" : "Show less") : (zh ? `展开全部 ${articles.length} 篇` : `Show all ${articles.length} posts`) }}
        <ChevronDown :style="{ transform: expanded ? 'rotate(180deg)' : '' }" />
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref } from "vue"
import { useI18n } from "vue-i18n"
import { ArrowUpRight, ChevronDown, Pin } from "lucide-vue-next"
import data from "@/data/blog.json"

const { locale } = useI18n()
const zh = computed(() => locale.value === "zh")
const { profileUrl, stats } = data
const number = new Intl.NumberFormat("en-US").format
const limit = 8
const expanded = ref(false)
const roll = ref(null)
const articles = (data.articles ?? []).map(post => {
  const parts = post.title.match(/^(.+?(?:第[一二三四五六七八九十百]+章|Chapter[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+))(?:(?:——|：)\s*)?(.+)$/)
  return { ...post, series: parts?.[1] ?? "", heading: parts?.[2] ?? post.title }
})
const posts = computed(() => expanded.value ? articles : articles.slice(0, limit))

async function toggle() {
  expanded.value = !expanded.value
  await nextTick()
  const index = expanded.value ? limit : limit - 1
  const link = roll.value.querySelectorAll(".entry")[index]
  link.focus({ preventScroll: true })
  link.scrollIntoView({ block: "center" })
}

// Only the upper part of the sheet recedes. Native scrolling controls the
// projection, so anchors, keyboard navigation and reverse scrolling still work.
let frame, observer, motion
function render() {
  frame = 0
  const sheet = roll.value
  const { top, bottom, width } = sheet.getBoundingClientRect()
  const height = window.innerHeight
  if (bottom < 0 || top > height) return
  const depth = height * .48
  const taper = motion.matches ? 0 : width < 600 ? .055 : .16
  const bend = y => Math.max(0, Math.min(1, 1 - y / depth)) ** 2
  const left = [], right = []
  for (let i = 0; i <= 16; i++) {
    const y = Math.min(depth, bottom) * i / 16
    const inset = 100 * taper * bend(y)
    left.push(`${inset}% ${y - top}px`)
    right.unshift(`${100 - inset}% ${y - top}px`)
  }
  const positions = Array.from(sheet.querySelectorAll("li"), row => {
    const rect = row.getBoundingClientRect()
    return [row.firstElementChild, rect.top + rect.height / 2]
  })
  sheet.style.setProperty("--edge", `polygon(${left.join(",")},0 100%,100% 100%,${right.join(",")})`)
  sheet.style.setProperty("--shade", `${-top}px`)
  for (const [entry, y] of positions) {
    const t = taper * bend(y)
    entry.style.transform = t ? `perspective(1000px) rotateX(${t * 240}deg) scale(${1 - t * 2})` : ""
  }
}
function schedule() {
  if (!frame) frame = requestAnimationFrame(render)
}
onMounted(() => {
  if (!roll.value) return
  motion = window.matchMedia("(prefers-reduced-motion: reduce)")
  motion.addEventListener("change", schedule)
  observer = new ResizeObserver(schedule)
  observer.observe(roll.value)
  window.addEventListener("scroll", schedule, { passive: true })
  window.addEventListener("resize", schedule)
  schedule()
})
onBeforeUnmount(() => {
  observer?.disconnect()
  motion?.removeEventListener("change", schedule)
  window.removeEventListener("scroll", schedule)
  window.removeEventListener("resize", schedule)
  cancelAnimationFrame(frame)
})
</script>

<style scoped>
.archive {
  --stock: #c2e1e8;
  --ink: #103449;
  --secondary: #305669;
  --blue: #00668e;
  color: var(--ink);
  font: 400 1rem/1.65 var(--modern-display);
}
:global(html.dark .archive) {
  --stock: #163e56;
  --ink: #f5f2e8;
  --secondary: #c1dbe1;
  --blue: #8adafa;
}
header, .line, header p, header a, button {
  display: flex;
  align-items: center;
  gap: .75rem;
}
header, .line { justify-content: space-between; }
header { margin: 0 2% 1.35rem; font-size: .9rem; color: var(--construct-muted); }
header p { flex-wrap: wrap; gap: .3em 1.4em; }
header a, button { white-space: nowrap; min-height: 44px; color: var(--klein); }
header a:hover, button:hover { text-decoration: underline; text-underline-offset: .3em; }
svg { display: inline-block; width: 1.2em; height: 1.2em; }
.roll { position: relative; isolation: isolate; padding: 2.25rem 0 2rem; }
.paper {
  position: absolute;
  inset: 0;
  z-index: -1;
  clip-path: var(--edge);
  background:
    linear-gradient(to bottom, #071c3330, transparent 100%) 0 var(--shade, 0px) / 100% 48vh no-repeat,
    linear-gradient(to right, #08233112, transparent 4% 96%, #08233112), var(--stock);
}
.paper::before, .paper::after {
  content: "";
  position: absolute;
  inset: 0;
}
.paper::before {
  background: url("../assets/pulp.webp");
  opacity: .38;
  mix-blend-mode: soft-light;
}
.paper::after {
  background:
    linear-gradient(#10334145, #fff6 23%, #fff1 47%, #0e273851 67%, #0e273818 72%, transparent) top / 100% 2.75rem no-repeat,
    linear-gradient(transparent, #07243b40 40%, #fff4 75%, #09273b30) bottom / 100% 1.5rem no-repeat;
}
.entry {
  position: relative;
  display: block;
  margin: 0 8%;
  padding: clamp(1.5rem, 3vw, 2.6rem) 0;
  overflow-wrap: anywhere;
}
.entry::after {
  content: "";
  position: absolute;
  inset: auto 0 0;
  height: 2px;
  background: var(--secondary);
  mask: url("../assets/pulp.webp") repeat;
  mask-mode: luminance;
  opacity: .65;
}
.line { color: var(--secondary); font-size: .875rem; }
.series { color: var(--blue); }
time { font: .8rem var(--modern-mono); white-space: nowrap; }
h3 {
  margin: .45em 0 .4em;
  font-size: clamp(1.55rem, 3vw, 2.5rem);
  line-height: 1.25;
  letter-spacing: -.035em;
  font-weight: 500;
  color: var(--ink);
}
h3 svg { width: .72em; height: .72em; margin-left: .35em; vertical-align: baseline; }
h3 span { position: relative; display: inline-block; max-width: 100%; }
h3 span::after {
  content: "";
  position: absolute;
  left: -.06em;
  right: -.08em;
  bottom: .04em;
  height: .23em;
  background: var(--blue);
  opacity: .6;
  mask: url("../assets/pulp.webp") repeat;
  mask-mode: luminance;
  clip-path: polygon(0 28%, 13% 10%, 54% 14%, 98% 0, 100% 67%, 82% 83%, 20% 95%, 1% 79%);
  transform-origin: left;
  transform: scaleX(0);
  transition: transform 320ms ease;
}
.entry:is(:hover,:focus-visible) h3 { color: var(--blue); }
.entry:is(:hover,:focus-visible) h3 span::after { transform: scaleX(1); }
.archive :focus-visible { outline: 2px solid var(--blue); outline-offset: 5px; }
.summary {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  font-family: system-ui, sans-serif;
  line-height: 1.8;
}
.notes { flex-wrap: wrap; margin-top: 1.25rem; font-size: .8rem; gap: .4rem 1rem; }
.details { margin-left: auto; }
@media (hover:hover) and (min-width: 761px) {
  .details { opacity: 0; transition: opacity 180ms; }
  .entry:is(:hover,:focus-visible) .details { opacity: 1; }
}
button { margin: 1rem auto 0; color: var(--blue); }
@media (min-width: 901px) {
  .archive { max-width: min(64rem, calc(100vw - 20rem)); margin-inline: auto; }
}
@media (max-width: 760px) {
  header { font-size: .8rem; }
  header p { display: grid; grid-template-columns: auto auto; gap: .1rem .7rem; }
  .entry { margin: 0 6%; }
  .line { font-size: .77rem; }
  .summary { font-size: .94rem; }
  .details { order: 3; width: 100%; }
  time { font-size: .72rem; }
}
@media (prefers-reduced-motion: reduce) {
  h3 span::after, .details { transition: none; }
  .paper { clip-path: none; background: var(--stock); }
}
</style>
