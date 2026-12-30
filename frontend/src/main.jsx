import React, {useState, useEffect, useRef} from 'react'
import {createRoot} from 'react-dom/client'
import {Catalog, Detail, Compare} from './Catalog'
import {Profile} from './Profile'
import './style.css'

function Home() {
  return <div className="hero"><div><p className="eyebrow">Tarjetas de crédito del Perú</p><h1>Encuentra una tarjeta para tu forma de gastar.</h1><p>Compara condiciones publicadas y estima cuánto podrías obtener al año según tus gastos y preferencias.</p><div className="actions"><a className="button" href="#catalogo">Explorar catálogo</a><a href="#perfil">Evaluar mi perfil →</a></div></div>
    <aside><h2>Antes de elegir</h2>{[['01','Revisa la membresía','Consulta el costo base y las condiciones de exoneración.'],['02','Compara beneficios','Contrasta hasta tres tarjetas y revisa sus fuentes.'],['03','Calcula tu resultado','Estima el beneficio anual después de los costos.']].map(([n,t,s]) => <div key={n}><small>{n}</small><section><h3>{t}</h3><p>{s}</p></section></div>)}</aside></div>
}
function About() {
  return <><h1>Sobre Osakard</h1><section className="panel"><h2>Cómo comparamos</h2><p>El catálogo utiliza versiones publicadas de condiciones bancarias con su fuente y vigencia. Los importes desconocidos se indican como «Sin verificar».</p><h2>Cómo recomendamos</h2><p>El motor evalúa compatibilidad, beneficio neto anual y preferencias. Puede abstenerse cuando faltan datos o el perfil requiere financiamiento. La aprobación depende del banco.</p><h2>Privacidad</h2><p>Puedes consultar sin registro. El cuestionario utiliza memoria temporal mientras estás en la pantalla.</p></section></>
}
function App() {
  const [route,setRoute] = useState(location.hash.slice(1) || 'inicio')
  const [selection,setSelection] = useState([])
  const main = useRef(null)
  useEffect(() => {const change = () => {setRoute(location.hash.slice(1) || 'inicio');main.current?.focus();window.scrollTo(0,0)}
    window.addEventListener('hashchange',change); return () => window.removeEventListener('hashchange',change)},[])
  function toggle(id,name) {setSelection(old => old.some(s => s.id === id) ? old.filter(s => s.id !== id) : old.length < 3 ? [...old,{id,name}] : old)}
  const [page,id] = route.split('/')
  let screen
  if (route === 'inicio') screen = <Home/>
  else if (route === 'catalogo') screen = <Catalog selection={selection} toggle={toggle}/>
  else if (route === 'comparar') screen = <Compare selection={selection} toggle={toggle}/>
  else if (route === 'perfil') screen = <Profile/>
  else if (route === 'metodo') screen = <About/>
  else if (/^(tarjeta|simular)\/[1-9]\d*$/.test(route)) screen = page === 'tarjeta' ? <Detail id={id}/> : <Profile key={id} cardId={id}/>
  else screen = <><h1>Página no encontrada</h1><a href="#inicio">Ir al inicio</a></>
  return <><a className="skip" href="#contenido" onClick={e => {e.preventDefault();main.current.focus()}}>Saltar al contenido</a><header><div className="wrap top"><a className="brand" href="#inicio">Osakard <i>Finance</i></a><nav aria-label="Principal">{Object.entries({catalogo:'Catálogo',comparar:'Comparar',perfil:'Mi perfil',metodo:'Método'}).map(([key,name]) => <a key={key} href={'#'+key} aria-current={page === key ? 'page' : undefined}>{name}</a>)}</nav></div></header>
  {import.meta.env.MODE === 'demo' && <div className="demo">{import.meta.env.VITE_API_ORIGIN ? 'Demostración' : 'Demostración local'} · Datos ficticios de prueba</div>}
  <main id="contenido" ref={main} tabIndex="-1" className="wrap">{screen}</main>
  <footer className="wrap">Osakard Finance · Perú <a href="#metodo">Metodología y privacidad</a></footer></>
}
createRoot(document.getElementById('root')).render(<App/>)
