<script setup>
import { ref, reactive } from 'vue'
import { sunPeriods, sunBarWidth, sunBarClockX } from '../composables/sunData'

const props = defineProps({
  // period : 'winter' | 'today' | 'summer' remplit width, color, border et label depuis composables/sunData.ts
  //          (et x si mode="clock"). Les props explicites restent prioritaires.
  period: { type: String, default: '' },
  // mode : 'clock' = barre calée sur l'axe des heures (x = heure du lever) ; 'duration' = x libre, seule la largeur compte
  mode:   { type: String, default: 'duration' },
  x:      { type: Number, default: undefined },
  y:      { type: Number, default: 30 },
  width:  { type: Number, default: undefined },
  height: { type: Number, default: 15 },
  color:  { type: String, default: undefined },
  border: { type: String, default: undefined },
  label:  { type: String, default: undefined },
})

const sun = props.period ? sunPeriods[props.period] : undefined
const x      = props.x      ?? (sun && props.mode === 'clock' ? sunBarClockX(props.period) : 30)
const width  = props.width  ?? (sun ? sunBarWidth(props.period) : 20)
const color  = props.color  ?? sun?.color  ?? 'rgba(255, 220, 0, 0.35)'
const border = props.border ?? sun?.border ?? 'rgba(255, 200, 0, 0.8)'
const label  = props.label  ?? sun?.label  ?? ''

const root = ref(null)
const dragging = ref(false)
const pos = reactive({ x, y: props.y })

const onMousedown = (e) => {
  dragging.value = true
  const start = { x: e.clientX, y: e.clientY }
  const orig  = { x: pos.x,     y: pos.y     }

  const onMove = (e) => {
    const r = root.value.getBoundingClientRect()
    pos.x = +Math.max(0, Math.min(100 - width,  orig.x + (e.clientX - start.x) / r.width  * 100)).toFixed(1)
    pos.y = +Math.max(0, Math.min(100 - props.height, orig.y + (e.clientY - start.y) / r.height * 100)).toFixed(1)
  }
  const onUp = () => {
    dragging.value = false
    console.log(`x="${pos.x}" y="${pos.y}"`)
    window.removeEventListener('mousemove', onMove)
    window.removeEventListener('mouseup', onUp)
  }
  window.addEventListener('mousemove', onMove)
  window.addEventListener('mouseup', onUp)
  e.preventDefault()
  e.stopPropagation()
}
</script>

<template>
  <div ref="root" class="absolute inset-0" style="pointer-events: none">
    <div
      class="absolute cursor-move select-none rounded flex items-center justify-center"
      :style="{
        left:   pos.x + '%',
        top:    pos.y + '%',
        width:  width + '%',
        height: height + '%',
        background: color,
        border: `2px solid ${border}`,
        pointerEvents: 'all',
        zIndex: 50,
      }"
      @mousedown="onMousedown"
    >
      <span class="text-xs text-yellow-900 font-medium">{{ label }}</span>
      <span v-if="dragging" class="absolute bottom-0.5 right-1 font-mono text-[9px] text-yellow-800 opacity-70">
        {{ pos.x }},{{ pos.y }}
      </span>
    </div>
  </div>
</template>
