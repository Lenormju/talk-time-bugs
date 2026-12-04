import { defineAppSetup } from '@slidev/types'
import { slides } from '#slidev/slides'
import { isHardSkipVisible } from '../composables/useSkipVisibility'

// Saute les slides `hardSkip: true` AVANT leur rendu (garde de routeur) :
// aucune animation parasite, la slide n'est jamais montée.
export default defineAppSetup(({ router }) => {
  const isSkipped = (no: number) => !!slides.value[no - 1]?.meta?.slide?.frontmatter?.hardSkip

  router.beforeEach((to, from) => {
    if (!isHardSkipVisible.value) return true
    const no = Number(to.params.no)
    // uniquement la vue de jeu (/:no) ; pas /presenter, /overview, /print, /export…
    if (to.name !== 'play' || !Number.isInteger(no) || !isSkipped(no)) return true

    const total = slides.value.length
    const fromNo = Number(from.params?.no)
    const step = Number.isInteger(fromNo) && fromNo > no ? -1 : 1
    for (const dir of [step, -step]) {
      let n = no + dir
      while (n >= 1 && n <= total && isSkipped(n)) n += dir
      if (n >= 1 && n <= total) return { path: `/${n}`, query: to.query }
    }
    return true
  })
})
