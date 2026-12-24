import React from 'react'

export const labels = {
  'Twelve identical monthly profiles of eligible domestic purchases in PEN.':'Se proyectan doce meses de compras nacionales elegibles en soles con el mismo perfil.',
  'Current published terms held constant, not guaranteed for the next year.':'Se mantienen las condiciones actuales durante el cálculo. Pueden cambiar durante el año.',
  'No currency conversion or monetary valuation of points or miles.':'La estimación excluye la conversión de monedas y la valorización de puntos y millas.',
  'Final annual cashback rounded half up to cents.':'El cashback anual se redondea al céntimo.',
  'Full monthly payment without financing or late fees.':'Se supone pago total mensual sin financiamiento ni mora.',
  free:'Sin cobro base', paid:'Con cobro base', unknown:'Sin verificar', cashback:'Cashback', points:'Puntos', miles:'Millas', discount:'Descuentos', other:'Otro', no_membership:'Sin membresía',
  annual_membership:'Membresía anual', insurance:'Seguro', cash_advance_fee:'Disposición de efectivo', foreign_transaction_fee:'Operación internacional',
  annual:'Anual', monthly:'Mensual', percentage:'Porcentaje', all:'Todas las categorías',
  financing_not_modeled:'El motor no estima intereses por financiamiento.', compare_published_rates_and_fees:'Consulta las tasas y comisiones en el comparador.',
  incomplete_effective_dates:'La vigencia está documentada parcialmente.', review_freshness:'La fecha de revisión requiere atención.',
  unknown_membership:'Membresía sin verificar.', incomplete_rates:'Tasas incompletas.', referential_rates:'Hay tasas referenciales.',
  unknown_rewards:'Beneficios sin verificar.', unknown_requirements:'Requisitos sin verificar.', incomplete_fees:'Comisiones incompletas.',
  waivers_not_applied:'La membresía base se muestra antes de exoneraciones.', published_conditions_only:'Se comparan condiciones publicadas.',
  mixed_currencies:'Hay importes en monedas distintas.', unverified_fee_coverage:'Hay costos sin verificar.',
  unknown_applicable_membership:'Se desconoce la membresía aplicable.', unknown_other_costs:'Otros costos sin verificar.', unknown_cashback:'Cashback sin verificar.',
  bank_review_required:'El banco evalúa cada solicitud.', benefit_presence_only_no_points_valuation:'Los puntos y millas no tienen una valorización monetaria.',
  no_visible_publications:'Aún no hay publicaciones vigentes.', no_eligible_options:'Ninguna opción cumple los criterios con la información disponible.',
  incomplete_estimate:'Estimación incompleta', negative_estimate:'Beneficio neto negativo', below_minimum_age:'Edad inferior al mínimo',
  below_minimum_income:'Ingreso inferior al mínimo', uncertain_income:'Rango de ingresos insuficiente para confirmar compatibilidad',
  unknown_age_compatibility:'Falta confirmar la edad', unknown_income_requirement:'Ingreso requerido sin verificar', manual_requirement:'Requisito de evaluación manual',
}
export const label = value => labels[value] || value?.replaceAll('_', ' ') || 'Sin verificar'
export const money = (value, currency) => value == null ? 'Sin verificar' : (currency === 'PEN' ? 'S/ ' : currency ? currency + ' ' : '') + value
export function Notes({ values = [] }) {
  return values.length > 0 && <ul className="notes">{values.map(value => <li key={value}>{label(value)}</li>)}</ul>
}
export function Resource({ state, children }) {
  if (state.error) return <div role="alert" className="panel"><p>{state.error}</p><button onClick={state.retry}>Reintentar</button></div>
  if (state.data === undefined) return <p role="status" className="panel">Consultando datos…</p>
  return children(state.data)
}
export function Source({ source }) {
  return source && /^https?:\/\//i.test(source.source_url) && <a href={source.source_url} target="_blank" rel="noreferrer">{source.title || source.publisher} ↗</a>
}
export function Conditions({ item }) {
  const c = item.conditions
  return <div className="conditions"><p>Red de pago: {item.card.payment_network || 'Sin verificar'} · Segmento: {item.card.card_segment || 'Sin verificar'}</p><p>Vigencia: {c.effective_from || 'Inicio sin verificar'} — {c.effective_to || 'Fin sin verificar'}</p>
    <p>Fuente de la versión {c.version_number}: <Source source={c.source}/> · Consulta: {c.source.retrieved_at.slice(0,10)}</p>
    {[
      ['Membresía y comisiones', c.fees, f => <>{label(f.fee_type)} · {money(f.amount,f.currency)} · {label(f.frequency)} {f.percentage_rate != null && '· '+f.percentage_rate+' %'} {f.conditions} {f.waivers.map(w => <span key={w.waiver_id}> · Exoneración: {w.description} <Source source={w.source}/></span>)}</>],
      ['Tasas', c.rates, r => <>{r.rate_type} · {label(r.transaction_type)} · {r.currency} · {r.min_rate ?? 'Sin verificar'} a {r.max_rate ?? 'Sin verificar'} % {r.conditions}</>],
      ['Recompensas', c.rewards, r => <>{label(r.reward_type)} · {r.reward_rate ?? 'Sin verificar'} {label(r.reward_unit)} · {label(r.category_scope)} {r.maximum_reward != null && '· Tope: '+r.maximum_reward+' '+label(r.cap_period)} {r.conditions} {r.exclusions}</>],
      ['Requisitos', c.requirements, r => <>{r.description} {r.minimum_income != null && money(r.minimum_income,r.currency)} {r.minimum_age != null && r.minimum_age+' años'}</>],
    ].map(([title,rows,render]) => <section key={title}><h3>{title}</h3>{rows.length ? <ul>{rows.map((row,i) => <li key={i}>{render(row)} · <Source source={row.source}/></li>)}</ul> : <p>Sin verificar</p>}</section>)}
    <Notes values={item.warnings}/></div>
}
