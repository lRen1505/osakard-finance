import React, { useState } from 'react'
import { useResource } from './api'
import { Conditions, label, Notes, Resource } from './shared'

const pageSize = 6
function Options({ values }) {
  return values.map(v => <option value={v} key={v}>{label(v)}</option>)
}
export function Catalog({ selection, toggle }) {
  const [filters,setFilters] = useState({})
  const [feeType,setFeeType] = useState('')
  const [currency,setCurrency] = useState('')
  const [page,setPage] = useState(0)
  const banks = useResource('/banks/')
  const query = new URLSearchParams({...filters, limit:pageSize, offset:page*pageSize})
  const results = useResource('/catalog/cards?'+query)
  function search(e) {
    e.preventDefault()
    const next = Object.fromEntries([...new FormData(e.currentTarget)].map(([k,v]) => [k,v.trim()]).filter(([,v]) => v))
    setFilters(next)
    setPage(0)
  }
  return <><h1>Catálogo de tarjetas</h1><form className="panel filters" onSubmit={search}>
    <label>Nombre de la tarjeta<input name="q" type="search" maxLength={150}/></label>
    <label>Banco<select name="bank_id"><option value="">Todos los bancos</option>{banks.data?.map(b => <option key={b.bank_id} value={b.bank_id}>{b.name}</option>)}</select></label>
    <label>Membresía<select name="membership"><option value="">Todas</option><Options values={['free','paid','unknown']}/></select></label>
    <label>Recompensa<select name="reward_type"><option value="">Todas</option><Options values={['cashback','points','miles','discount','other']}/></select></label>
    <label>Tipo de costo<select name="fee_type" value={feeType} onChange={e => {setFeeType(e.target.value);setCurrency('')}}><option value="">Todos los costos</option><Options values={['annual_membership','insurance','cash_advance_fee','foreign_transaction_fee','other']}/></select></label>
    <label>Moneda<select name="currency" disabled={!feeType} value={currency} onChange={e => setCurrency(e.target.value)}><option value="">Todas</option><option>PEN</option><option>USD</option></select></label>
    <label>Costo fijo máximo<input key={feeType+currency} name="max_amount" inputMode="decimal" pattern="(0|[1-9][0-9]{0,11})([.][0-9]{1,2})?" disabled={!currency}/></label>
    <button>Buscar</button><button type="reset" className="secondary" onClick={() => {setFilters({});setPage(0);setFeeType('');setCurrency('')}}>Limpiar filtros</button>
  </form>{banks.error && <p role="alert">Filtro de bancos no disponible. <button onClick={banks.retry}>Reintentar bancos</button></p>}
  <p aria-live="polite">{selection.length} de 3 seleccionadas · <a href="#comparar">Ver comparación</a></p>
  <Resource state={results}>{data => <>{data.items.length ? <div className="cards">{data.items.map(item => {
    const id = item.card.card_id, checked = selection.some(s => s.id === id)
return <article className="panel" key={id}><small>{item.bank.name}</small><h2><a href={'#tarjeta/'+id}>{item.card.name}</a></h2><p>{[item.card.payment_network?.trim(), 'Membresía: ' + label(item.membership)].filter(Boolean).join(' · ')}</p><label className="choice"><input type="checkbox" checked={checked} disabled={!checked && selection.length >= 3} onChange={() => toggle(id,item.card.name)}/>Comparar {item.card.name}</label></article>
  })}</div> : <div className="panel"><h2>{Object.keys(filters).length ? 'Sin coincidencias' : 'Aún no hay tarjetas publicadas'}</h2><p>{Object.keys(filters).length ? 'Prueba con otro nombre o limpia los filtros.' : 'Aquí aparecerán las tarjetas con condiciones revisadas. Puedes explorar el cuestionario mientras tanto.'}</p></div>}
    <nav aria-label="Paginación"><button disabled={!page} onClick={() => setPage(page-1)}>Anterior</button><span>Página {page+1}</span><button disabled={!data.has_more} onClick={() => setPage(page+1)}>Siguiente</button></nav></>}</Resource></>
}
export function Detail({id}) {
  const state = useResource('/catalog/cards/'+id)
  return <><a href="#catalogo">← Catálogo</a><Resource state={state}>{item => <><h1>{item.card.name}</h1><p>{item.bank.name}</p><a className="button" href={'#simular/'+id}>Simular beneficio anual</a><div className="panel"><Conditions item={item}/></div></>}</Resource></>
}
export function Compare({ selection,toggle }) {
  const state = useResource(selection.length >= 2 ? '/comparisons' : null,{card_ids:selection.map(s => s.id)})
  return <><h1>Comparar tarjetas</h1><p>Selecciona dos o tres tarjetas en el <a href="#catalogo">catálogo</a>.</p><div className="actions">{selection.map(s => <button key={s.id} className="secondary" onClick={() => toggle(s.id,s.name)}>Quitar {s.name}</button>)}</div>
    {selection.length >= 2 && <Resource state={state}>{data => <><Notes values={data.warnings}/><div className="cards">{data.items.map(item => <article className="panel" key={item.card.card_id}><small>{item.bank.name}</small><h2>{item.card.name}</h2><p>Membresía: {label(item.membership)}</p><Conditions item={item}/><a href={'#simular/'+item.card.card_id}>Simular esta tarjeta</a></article>)}</div></>}</Resource>}</>
}
