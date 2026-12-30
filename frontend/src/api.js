import { useEffect, useState } from 'react'

export async function request(path, { body, signal } = {}) {
  const response = await fetch((import.meta.env.VITE_API_ORIGIN || '') + '/api/v1' + path, {
    method: body ? 'POST' : 'GET', signal, cache: 'no-store',
    headers: body ? { 'Content-Type': 'application/json' } : {},
    body: body ? JSON.stringify(body) : undefined,
  })
  if (!response.ok) {
    const messages = { 404: 'La publicación seleccionada ya no está disponible.', 422: 'Revisa los valores y las categorías del formulario.', 400: 'La categoría seleccionada ya no está disponible.' }
    throw new Error(messages[response.status] || 'No pudimos consultar la API. Inténtalo de nuevo.')
  }
  if (import.meta.env.VITE_API_ORIGIN &&
      response.headers.get('X-Osakard-Mode') !== (import.meta.env.MODE === 'demo' ? 'demo' : 'catalog')) {
    throw new Error('El entorno de la API no corresponde a esta aplicación.')
  }
  return response.json()
}

export function useResource(path, body) {
  const key = JSON.stringify([path, body])
  const [state, setState] = useState({})
  const [attempt, setAttempt] = useState(0)
  useEffect(() => {
    if (!path) return
    const controller = new AbortController()
    const [endpoint, payload] = JSON.parse(key)
    request(endpoint, { body: payload, signal: controller.signal })
      .then(data => { if (!controller.signal.aborted) setState({ key, attempt, data }) })
      .catch(error => { if (!controller.signal.aborted) setState({ key, attempt, error: error.message }) })
    return () => controller.abort()
  }, [path, key, attempt])
  return { ...(state.key === key && state.attempt === attempt ? state : {}), retry: () => setAttempt(v => v + 1) }
}
