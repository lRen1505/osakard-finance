import React, { useState, useRef, useEffect } from 'react'
import { request, useResource } from './api'
import { money, label, Notes, Resource } from './shared'

const decimal = '(0|[1-9][0-9]{0,11})([.][0-9]{1,2})?'
function Amount({name,title,required=false}) {
  return <label>{title}<input name={name} inputMode="decimal" pattern={decimal} required={required} placeholder="0.00" title="Usa un punto y hasta dos decimales"/></label>
}
function Estimate({simulation}) {
  const e = simulation.estimate
  const memberships = simulation.product.conditions.fees.filter(f => f.fee_type === 'annual_membership')
  const base = memberships.length === 1 ? memberships[0] : null
  return <><dl><div><dt>Membresía base anual</dt><dd>{money(base?.amount,base?.currency)}</dd></div>{Object.entries({annual_spend:'Gasto anual',cashback:'Cashback',membership:'Cargo de membresía estimado',other_costs:'Otros costos',annual_costs:'Costos anuales',net_benefit:'Beneficio neto anual'}).map(([key,title]) => <div key={key}><dt>{title}</dt><dd>{money(e[key],simulation.currency)}</dd></div>)}
    <div><dt>Exoneración</dt><dd>{e.waived == null ? 'Sin verificar' : e.waived ? 'Aplica' : 'No aplica'}</dd></div></dl><Notes values={e.warnings}/><Notes values={simulation.assumptions}/></>
}
function Recommendations({result}) {
  return <><h2>{result.status === 'abstained' ? 'No podemos recomendar una tarjeta' : 'Alternativas para tu perfil'}</h2><Notes values={result.notices}/>
    {Object.entries(result.exclusions).map(([reason,count]) => <p key={reason}>{label(reason)} · {count}</p>)}
    {result.alternatives.map(a => <article className="panel" key={a.rank}><h3>{a.rank}. {a.simulation.product.card.name}</h3><Notes values={a.reasons}/><Estimate simulation={a.simulation}/><a href={'#tarjeta/'+a.simulation.product.card.card_id}>Ver condiciones y fuentes</a></article>)}<p>{result.disclaimer}</p></>
}
export function Profile({cardId}) {
  const categories = useResource('/spending-categories/')
  const card = useResource(cardId ? '/catalog/cards/'+cardId : null)
  const [result,setResult] = useState(null), [error,setError] = useState(''), [busy,setBusy] = useState(false)
  const active = useRef(null), output = useRef(null)
  useEffect(() => () => active.current?.abort(), [])
  useEffect(() => { if (result) output.current?.focus() }, [result])
  async function submit(event) {
    event.preventDefault()
    const f = new FormData(event.currentTarget)
    setResult(null); setError('')
    const spending = [...f].filter(([k,v]) => k.startsWith('spend-') && v !== '').map(([k,amount]) => ({category_id:k === 'spend-other' ? null : Number(k.slice(6)),amount}))
    if (!spending.length) {setError('Indica al menos un gasto mensual. Puedes escribir cero.');return}
    const body = {payment_mode:f.get('mode'), currency:'PEN', monthly_spending:spending}
    if (f.get('transactions')) body.monthly_transactions = Number(f.get('transactions'))
    if (cardId) body.card_id = Number(cardId)
    else {
      body.income_min = f.get('min'); body.income_max = f.get('max')
      if (Number(body.income_min) > Number(body.income_max)) {setError('El ingreso máximo debe ser igual o mayor que el mínimo.');return}
      if (f.get('age')) body.age = Number(f.get('age'))
      body.preferences = f.getAll('preference')
    }
    active.current?.abort()
    const controller = new AbortController()
    active.current = controller
    setBusy(true)
    try {const data = await request(cardId ? '/simulations/annual' : '/recommendations',{body,signal:controller.signal}); if (!controller.signal.aborted) setResult(data)}
    catch(err) {if (!controller.signal.aborted) setError(err.message)}
    finally {if (!controller.signal.aborted) setBusy(false)}
  }
  return <><h1>{cardId ? 'Simulador anual' : 'Tu perfil financiero'}</h1>
    {cardId && <Resource state={card}>{item => <p>{item.bank.name} · {item.card.name}</p>}</Resource>}
    <p>Usamos tus respuestas solo durante esta consulta. Ingresa los importes mensuales en soles.</p>
    <form className="panel" autoComplete="off" onSubmit={submit} onChange={() => {active.current?.abort();setBusy(false);setResult(null);setError('')}}>
    {!cardId && <fieldset><legend>Ingresos y edad</legend><div className="fields"><Amount name="min" title="Ingreso mínimo mensual (S/)" required/><Amount name="max" title="Ingreso máximo mensual (S/)" required/><label>Edad (opcional)<input name="age" type="number" min="0" max="120"/></label></div></fieldset>}
    <fieldset><legend>Gasto mensual</legend><div className="fields"><Amount name="spend-other" title="Gasto sin categoría (S/)"/>{categories.data?.map(c => <Amount key={c.category_id} name={'spend-'+c.category_id} title={c.name+' (S/)'}/>)}</div>
      {categories.error && <button type="button" onClick={categories.retry}>Reintentar categorías</button>}
      <div className="fields"><label>Transacciones mensuales (opcional)<input name="transactions" type="number" min="0" max="1000000"/></label>
      <label>Forma de pago<select name="mode"><option value="full">Pago total cada mes</option><option value="financed">Financiamiento</option></select></label></div></fieldset>
    {!cardId && <fieldset><legend>Preferencias</legend><div className="actions">{['cashback','points','miles','discount','no_membership'].map(p => <label className="choice" key={p}><input type="checkbox" name="preference" value={p}/>{label(p)}</label>)}</div></fieldset>}
    <button disabled={busy || Boolean(cardId && !card.data)}>{cardId ? 'Calcular estimación' : 'Obtener recomendaciones'}</button></form>
    {busy && <p role="status">Calculando…</p>}{error && <p role="alert">{error}</p>}
    {result && <section ref={output} tabIndex="-1" aria-label="Resultado" className="panel">{cardId ? <><h2>Estimación anual</h2><Estimate simulation={result}/></> : <Recommendations result={result}/>}</section>}</>
}
