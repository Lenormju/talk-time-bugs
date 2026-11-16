// Source unique des durées de jour affichées dans le talk (slides « Pourquoi s'infliger ça ? »
// et « Avez-vous remarqué ? », via SunDuration, et repères de WorkAndSchoolSchedule).
//
// À REFAIRE à chaque conférence : ne changer que la période `today` ci-dessous.
// Données : Paris (48.8566 N / 2.3522 E), API
// https://api.sunrise-sunset.org/json?lat=48.8566&lng=2.3522&date=YYYY-MM-DD&formatted=0&tzid=Europe/Paris
// Toutes les heures sont décimales et exprimées en heure d'été (UTC+2) : l'API répond en UTC+1 en hiver,
// donc ajouter 1 h aux lever/coucher d'hiver (le référentiel est celui de la frise de WorkAndSchoolSchedule).
//   - solstice d'hiver 2026-12-21 : lever 08:41:09, coucher 16:56:08 (UTC+1) -> 9.686 / 17.936
//   - aujourd'hui 2026-11-17      : lever 08:02:42, coucher 17:08:22 (UTC+1) -> 9.045 / 18.139
//   - solstice d'été 2026-06-21   : lever 05:46:55, coucher 21:57:54 (UTC+2) -> 5.782 / 21.965

export type SunPeriod = 'winter' | 'today' | 'summer'

export const sunPeriods: Record<SunPeriod, { label: string, rise: number, set: number, color: string, border: string }> = {
  winter: { label: "Solstice d'hiver", rise: 9.686, set: 17.936, color: 'rgba(147,197,253,0.3)', border: 'rgba(147,197,253,0.5)' },
  today:  { label: "Aujourd'hui (17 novembre)", rise: 9.045, set: 18.139, color: 'rgba(134,239,172,0.3)', border: 'rgba(134,239,172,0.5)' },
  summer: { label: "Solstice d'été", rise: 5.782, set: 21.965, color: 'rgba(253,224,71,0.3)', border: 'rgba(253,224,71,0.5)' },
}

// Axe des heures de WorkAndSchoolSchedule : x(h) = 20 + 40·h dans un viewBox de 1000,
// soit 3,56 % de la slide par heure, l'axe (0 h) partant à ~7,3 % de la slide.
export const PERCENT_PER_HOUR = 3.56
export const AXIS_START_PERCENT = 7.3

export const sunBarWidth = (p: SunPeriod) => PERCENT_PER_HOUR * (sunPeriods[p].set - sunPeriods[p].rise)
export const sunBarClockX = (p: SunPeriod) => AXIS_START_PERCENT + PERCENT_PER_HOUR * sunPeriods[p].rise
