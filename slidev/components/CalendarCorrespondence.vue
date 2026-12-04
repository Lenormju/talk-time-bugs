<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'

const ribbonRef = ref<HTMLElement | null>(null)

function onWheel(e: WheelEvent) {
  if (!ribbonRef.value) return
  e.preventDefault()
  ribbonRef.value.scrollLeft += e.deltaY
}

onUnmounted(() => {
  ribbonRef.value?.removeEventListener('wheel', onWheel)
})

// Simple date arithmetic over Oct / Nov (all we need for 1582)
const DAYS_IN: Record<string, number> = { Oct: 31, Nov: 30 }
const MONTH_ORDER = ['Oct', 'Nov']

function addDays(month: string, day: number, delta: number): { month: string; day: number } {
  let m = month
  let d = day + delta
  while (d > DAYS_IN[m]) {
    d -= DAYS_IN[m]
    m = MONTH_ORDER[MONTH_ORDER.indexOf(m) + 1]
  }
  return { month: m, day: d }
}

// Ruban « tel que vécu » : on commence le 2 oct. (Julien), quand les deux
// lignes affichent encore la même date. Après le 4 oct., la ligne Grégorien
// saute directement au 15 : +10 jours d'un coup.
const TOTAL_DAYS = 30
const START_DAY = 2
const LAST_JULIAN_DAY = 4 // Julian Oct 4 1582 is followed by Gregorian Oct 15
const GAP = 10

const columns = Array.from({ length: TOTAL_DAYS }, (_, i) => {
  const julian = addDays('Oct', START_DAY, i)
  const jumped = julian.month !== 'Oct' || julian.day > LAST_JULIAN_DAY
  return {
    julian,
    gregorian: jumped ? addDays(julian.month, julian.day, GAP) : julian,
    highlight: julian.month === 'Oct' && julian.day === LAST_JULIAN_DAY + 1,
  }
})

onMounted(() => {
  if (ribbonRef.value) {
    const transitionCol = ribbonRef.value.querySelector<HTMLElement>('.col-jump')
    if (transitionCol) {
      transitionCol.scrollIntoView({ inline: 'center', block: 'nearest' })
    }
    ribbonRef.value.addEventListener('wheel', onWheel, { passive: false })
  }
})
</script>

<template>
  <div class="wrapper">
    <!-- Fixed label column -->
    <div class="labels">
      <div class="label">Julien</div>
      <div class="row-divider" />
      <div class="label">Grégorien</div>
    </div>

    <!-- Scrollable day ribbon -->
    <div ref="ribbonRef" class="ribbon-container">
      <div class="ribbon">
        <div
          v-for="(col, i) in columns"
          :key="i"
          :class="['column', col.highlight && 'col-jump']"
        >
          <!-- Julian cell -->
          <div class="cell">
            <span class="month">{{ col.julian.month }}</span>
            <span class="day">{{ col.julian.day }}</span>
          </div>

          <!-- Row divider inside column -->
          <div class="cell-divider" />

          <span v-if="col.highlight" class="badge">+10 j</span>

          <!-- Gregorian cell -->
          <div class="cell">
            <span class="month">{{ col.gregorian.month }}</span>
            <span class="day">{{ col.gregorian.day }}</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.wrapper {
  display: flex;
  flex-direction: row;
  height: 110px;
  border: 1px solid #d0d0d0;
  border-radius: 8px;
  overflow: hidden;
  background: #f8f8f8;
  font-family: ui-monospace, 'Cascadia Code', 'JetBrains Mono', monospace;
}

/* ── Labels ─────────────────────────────────────────────── */
.labels {
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  width: 112px;
  border-right: 1px solid #d0d0d0;
  background: #f0f0f0;
}

.label {
  flex: 1;
  display: flex;
  align-items: center;
  padding: 0 16px;
  font-size: 0.78rem;
  font-weight: 600;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: #777;
}

.row-divider {
  height: 1px;
  background: #d0d0d0;
  flex-shrink: 0;
}

/* ── Ribbon ──────────────────────────────────────────────── */
.ribbon-container {
  flex: 1;
  overflow-x: auto;
  overflow-y: hidden;
  scrollbar-width: thin;
  scrollbar-color: #bbb transparent;
}

.ribbon-container::-webkit-scrollbar {
  height: 4px;
}
.ribbon-container::-webkit-scrollbar-track {
  background: transparent;
}
.ribbon-container::-webkit-scrollbar-thumb {
  background: #bbb;
  border-radius: 2px;
}

.ribbon {
  display: flex;
  flex-direction: row;
  height: 100%;
}

/* ── Columns ─────────────────────────────────────────────── */
.column {
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  width: 76px;
  border-right: 1px solid #e0e0e0;
  transition: background 0.2s;
}

.column:last-child {
  border-right: none;
}

/* Jump column — Julian Oct 5 / Gregorian Oct 15 */
.col-jump {
  position: relative;
  background: rgba(255, 107, 53, 0.1);
  border-left: 3px solid #ff6b35;
}

.col-jump .month,
.col-jump .day {
  color: #e04800;
}

.badge {
  position: absolute;
  left: 0;
  top: 50%;
  transform: translate(-50%, -50%);
  z-index: 1;
  padding: 2px 8px;
  border-radius: 999px;
  background: #ff6b35;
  color: white;
  font-size: 0.75rem;
  font-weight: 700;
  white-space: nowrap;
}

/* ── Cells ───────────────────────────────────────────────── */
.cell {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 1px;
}

.cell-divider {
  height: 1px;
  background: #e0e0e0;
  flex-shrink: 0;
}

.month {
  font-size: 0.62rem;
  letter-spacing: 0.06em;
  color: #aaa;
  text-transform: uppercase;
}

.day {
  font-size: 1.15rem;
  font-weight: 700;
  color: #333;
  line-height: 1;
}
</style>
