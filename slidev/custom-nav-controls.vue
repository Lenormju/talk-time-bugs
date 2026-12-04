<script setup lang="ts">
import { isTimeVisible, toggleTimeVisibility } from './composables/useTimeVisibility'
import { isHardSkipVisible, toggleHardSkip } from './composables/useSkipVisibility'
</script>

<template>
  <button
    class="slidev-icon-btn"
    :title="isTimeVisible ? 'Hide time' : 'Show time'"
    @click="toggleTimeVisibility"
  >
    <carbon:time v-if="isTimeVisible" />
    <carbon:time-filled v-else />
  </button>
  <button
    class="slidev-icon-btn"
    :title="isHardSkipVisible ? 'Ne plus sauter les slides hard-skip' : 'Sauter les slides hard-skip'"
    @click="toggleHardSkip"
  >
    <carbon:view-off v-if="isHardSkipVisible" />
    <carbon:view v-else />
  </button>
</template>
