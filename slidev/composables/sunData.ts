// Source unique des durées de jour affichées dans le talk (slides « Pourquoi s'infliger ça ? »
// et « Avez-vous remarqué ? », via SunDuration, et repères de WorkAndSchoolSchedule).
//
// À REFAIRE à chaque conférence : la période `today`, et les solstices si la ville change.
// Données : ville du talk, ici Lyon (45.7640 N / 4.8357 E) pour le DevFest Lyon ; Paris (48.8566 N / 2.3522 E) jusqu'à AlpesCraft. API
// https://api.sunrise-sunset.org/json?lat=45.7640&lng=4.8357&date=YYYY-MM-DD&formatted=0&tzid=Europe/Paris
// Toutes les heures sont décimales et exprimées en heure d'été (UTC+2) : l'API répond en UTC+1 en hiver,
// donc ajouter 1 h aux lever/coucher d'hiver (le référentiel est celui de la frise de WorkAndSchoolSchedule).
//   - solstice d'hiver 2026-12-21 : lever 08:18:31, coucher 16:58:54 (UTC+1) -> 9.309 / 17.982
//   - aujourd'hui 2026-12-04      : lever 08:04:31, coucher 16:57:09 (UTC+1) -> 9.075 / 17.953
//   - solstice d'été 2026-06-21   : lever 05:50:47, coucher 21:34:10 (UTC+2) -> 5.846 / 21.569

export type SunPeriod = 'winter' | 'today' | 'summer'

export const sunPeriods: Record<SunPeriod, { label: string, rise: number, set: number, color: string, border: string }> = {
  winter: { label: "Solstice d'hiver", rise: 9.309, set: 17.982, color: 'rgba(147,197,253,0.3)', border: 'rgba(147,197,253,0.5)' },
  today:  { label: "Aujourd'hui (4 décembre)", rise: 9.075, set: 17.953, color: 'rgba(134,239,172,0.3)', border: 'rgba(134,239,172,0.5)' },
  summer: { label: "Solstice d'été", rise: 5.846, set: 21.569, color: 'rgba(253,224,71,0.3)', border: 'rgba(253,224,71,0.5)' },
}

// Axe des heures de WorkAndSchoolSchedule : x(h) = 20 + 40·h dans un viewBox de 1000,
// soit 3,56 % de la slide par heure, l'axe (0 h) partant à ~7,3 % de la slide.
export const PERCENT_PER_HOUR = 3.56
export const AXIS_START_PERCENT = 7.3

export const sunBarWidth = (p: SunPeriod) => PERCENT_PER_HOUR * (sunPeriods[p].set - sunPeriods[p].rise)
export const sunBarClockX = (p: SunPeriod) => AXIS_START_PERCENT + PERCENT_PER_HOUR * sunPeriods[p].rise
