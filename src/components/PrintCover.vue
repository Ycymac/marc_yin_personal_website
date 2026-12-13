<template>
  <section id="home" class="cover" ref="sectionRef">
    <header :class="{ compact }">
      <a class="signature" href="#home" :aria-label="zh ? 'Marc Yin，返回顶部' : 'Marc Yin, back to top'">
        <svg aria-hidden="true" viewBox="-24 -24 48 48">
          <rect v-for="i in 5" :key="i" x="-5" y="-21" width="10" height="14" :transform="`rotate(${i * 72})`" />
        </svg>
        <span class="wordmark" aria-hidden="true">Marc Yin</span>
      </a>
      <nav>
        <a v-for="item in sections" :key="item" :href="'#' + item">
          {{ item === 'blog' ? (zh ? '博客' : 'Blog') : t('IntroSection.' + (item === 'experience' ? 'timeline' : item)) }}
        </a>
      </nav>
      <a href="https://github.com/Ycymac" target="_blank" rel="noreferrer">GitHub <ArrowUpRight /></a>
    </header>

    <div class="print">
      <div class="ink" aria-hidden="true"></div>
      <h1 aria-label="殷晨晏 Marc Yin">
        <span v-if="!greeting" class="name-intro" aria-hidden="true">
          {{ zh ? "我的名字是" : "My name is" }}
        </span>
        <span class="chinese" :class="{ revealed: !greeting }" lang="zh">殷晨晏</span>
        <span v-if="greeting" class="hello typed-name" lang="en" aria-hidden="true">
          <span class="measure">Hello</span>
          <span class="typing">{{ greetingText.slice(0, typed) }}</span>
        </span>
        <span class="typed-name" lang="en" aria-hidden="true">
          <span class="measure">{{ name }}</span>
          <span class="typing" :class="{ finished: typed === name.length }" v-if="!greeting && typed">{{ name.slice(0, typed) }}</span>
        </span>
      </h1>
    </div>

    <div class="caption">
      <div>
        <p>{{ zh ? "后端开发者" : "Backend Developer" }}</p>
        <small>Java · Spring Boot · AI</small>
      </div>
      <a href="#about"><ArrowDown /> {{ zh ? "向下滚动" : "Scroll" }}</a>
    </div>
  </section>
</template>

<script setup>
import { computed, onMounted, onBeforeUnmount, ref } from "vue"
import { useI18n } from "vue-i18n"
import { ArrowDown, ArrowUpRight } from "lucide-vue-next"
import { useSectionObserver } from "@/composables/useInView"

const props = defineProps({ onVisible: { type: Function, required: true } })
const sectionRef = useSectionObserver("Home", 0.75, props.onVisible)
const { t, locale } = useI18n()
const zh = computed(() => locale.value === "zh")
const name = "Marc Yin"
const greetingText = "Hello"
const greeting = ref(true)
const typed = ref(0)
let typingTimer
function typeLine() {
  const line = greeting.value ? greetingText : name
  typed.value++
  if (typed.value < line.length) {
    typingTimer = window.setTimeout(typeLine, 105)
  } else if (greeting.value) {
    typingTimer = window.setTimeout(() => {
      greeting.value = false
      typed.value = 0
      typingTimer = window.setTimeout(typeLine, 420)
    }, 620)
  }
}
const compact = ref(false)
function updateMark() {
  // A small dead zone prevents trackpad bounce from replaying the transition.
  if (window.scrollY > 12) compact.value = true
  else if (window.scrollY <= 2) compact.value = false
}
onMounted(() => {
  updateMark()
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    greeting.value = false
    typed.value = name.length
  } else typingTimer = window.setTimeout(typeLine, 180)
  window.addEventListener("scroll", updateMark, { passive: true })
})
onBeforeUnmount(() => {
  window.clearTimeout(typingTimer)
  window.removeEventListener("scroll", updateMark)
})

const sections = ["about", "projects", "blog", "skills", "experience"]
</script>

<style scoped>
.cover {
  display: grid;
  --header-height: 44px;
  --gutter: clamp(1rem, 4vh, 3rem);
  grid-template-rows: 1fr auto;
  width: 100%;
  min-height: 100svh;
  padding: calc(var(--gutter) + var(--header-height)) 4vw var(--gutter);
  z-index: 10;
  font: 500 1rem/1.2 var(--modern-display);
  color: var(--construct-text);
  isolation: isolate;
}
#home.cover::before { content: none; }
header, nav, a, .caption { display: flex; align-items: center; }
header, .caption { justify-content: space-between; position: relative; z-index: 1; }
header {
  position: fixed;
  inset: 0 0 auto;
  padding: var(--gutter) 4vw .4rem;
  transition: padding-top 360ms ease, background-color 250ms ease;
}
header.compact {
  padding-top: .4rem;
  background-color: var(--marble);
}
header.compact::before {
  content: "";
  position: absolute;
  inset: 0;
  background: url("../assets/pulp.webp");
  opacity: .095;
  z-index: -1;
  pointer-events: none;
}
nav, .caption a { position: absolute; left: 50%; transform: translateX(-50%); }
nav { gap: clamp(1rem, 3vw, 4rem); }
a { gap: .35em; min-height: 44px; white-space: nowrap; }
a:hover, a:focus-visible { color: var(--klein); text-decoration: underline; text-underline-offset: .28em; }
svg { width: 1.2em; height: auto; }
.signature { font-size: 1.45rem; letter-spacing: -.055em; }
.signature:is(:hover, :focus-visible) { text-decoration: none; }
.signature:focus-visible { outline: 2px solid var(--klein); outline-offset: 3px; }
.signature svg { flex: none; width: 1.65em; fill: var(--klein); }
.wordmark {
  overflow: hidden;
  max-width: 4em;
  transition: max-width 380ms cubic-bezier(.22,.75,.25,1), opacity 220ms ease;
}
.compact .wordmark { max-width: 0; opacity: 0; }
.print { position: relative; display: grid; place-items: center; min-height: 20rem; }
.ink {
  position: absolute;
  width: min(83svh, 92vw);
  aspect-ratio: 1;
  background: var(--pigment);
  mask-size: contain;
  mask-image: url("../assets/impression.webp"), radial-gradient(closest-side, black 86%, transparent);
  mask-mode: luminance, alpha;
  mask-composite: intersect;
  pointer-events: none;
  z-index: -1;
}
#home.cover h1 {
  position: relative;
  font: 500 clamp(4rem, min(14svh, 15vw), 13rem)/1 var(--modern-display);
  text-align: center;
  letter-spacing: -.065em;
  padding-right: .08em;
}
h1 > span { display: block; }
.name-intro {
  position: absolute;
  left: .25em;
  bottom: calc(100% + .65em);
  font-size: clamp(.875rem, .16em, 1.5rem);
  line-height: 1.3;
  letter-spacing: .04em;
  opacity: 0;
  pointer-events: none;
  user-select: none;
}
.typed-name { display: grid; white-space: pre; }
.measure, .typing { grid-area: 1 / 1; }
.measure { visibility: hidden; }
.typing { position: relative; justify-self: start; }
.typing::after {
  content: "";
  position: absolute;
  top: .16em;
  left: calc(100% + .09em);
  height: .7em;
  width: .035em;
  background: currentColor;
}
@media (prefers-reduced-motion: no-preference) {
  .typing.finished::after { animation: cursor-blink 1.15s steps(1) infinite; }
  .name-intro { animation: introduce 2.7s ease-in-out both; }
  @keyframes introduce {
    0% { opacity: 0; transform: translateY(.25em); }
    8%, 82% { opacity: 1; transform: translateY(0); }
    100% { opacity: 0; transform: translateY(-.4em); }
  }
  .chinese { transition: opacity 320ms ease 180ms; }
  @keyframes cursor-blink { 55% { opacity: 0; } }
}
.hello { position: absolute; inset: 0; margin: auto; width: max-content; height: 1em; }
.chinese.revealed { opacity: 1; }
.chinese { opacity: 0; font-size: .25em; letter-spacing: .22em; margin: 0 -.22em .36em 0; }
.caption p { font-size: clamp(1.1rem, 2vw, 1.8rem); letter-spacing: -.045em; }
small { display: block; margin-top: .42em; font: .84rem var(--modern-mono); }
@media (prefers-reduced-motion: no-preference) {
  .ink { animation: impress 1.2s ease-out; }
  @keyframes impress { from { opacity: .15; transform: rotate(-12deg) scale(.93); } }
}
@media (max-width: 760px) {
  .cover { --header-height: 88px; }
  header { flex-wrap: wrap; }
  nav { order: 3; position: static; transform: none; width: 100%; justify-content: space-between; gap: 0; font-size: .88rem; }
  .ink { width: min(112vw, 70svh); }
  #home.cover h1 { font-size: 19vw; }
  .caption { padding-bottom: 3.5rem; }
  .caption a { position: static; transform: none; }
}
@media (prefers-reduced-motion: reduce) {
  header, .wordmark { transition: none; }
}
</style>
