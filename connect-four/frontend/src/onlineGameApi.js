const rooms = '/api/online/rooms'

export function createOnlineCredential() {
  const bytes = crypto.getRandomValues(new Uint8Array(32))
  return btoa(String.fromCharCode(...bytes)).replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '')
}

export async function onlineRequest(credential, suffix, payload, signal) {
  // 每次同步前會等待 500 毫秒，剩餘時間留給請求及回應本文。
  const timeout = AbortSignal.timeout(suffix.endsWith('/sync') ? 4500 : 5000)
  const response = await fetch(`${rooms}${suffix}`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${credential}`, 'Content-Type': 'application/json' },
    body: payload === undefined ? undefined : JSON.stringify(payload),
    signal: signal ? AbortSignal.any([signal, timeout]) : timeout,
  })
  const result = await response.json()
  if (!response.ok) {
    const error = new Error(result.message || '目前無法連線，請稍後再試。')
    if (response.status >= 400 && response.status < 500) error.apiCode = result.code
    throw error
  }
  return result
}

export function onlineCommand(credential, path, fields, operationId = crypto.randomUUID()) {
  return onlineRequest(credential, path, { ...fields, operationId })
}

const roomKey = 'connect-four-online-room'
const credentialKey = 'connect-four-online-credential'

const pendingKey = 'connect-four-online-entry'

export function pendingEntry() {
  if (!sessionStorage.getItem(credentialKey)) return null
  return JSON.parse(sessionStorage.getItem(pendingKey))
}

export function saveEntry(entry) {
  if (entry) sessionStorage.setItem(pendingKey, JSON.stringify(entry))
  else sessionStorage.removeItem(pendingKey)
}

export function savedOnlineRoom() {
  return sessionStorage.getItem(credentialKey) && sessionStorage.getItem(roomKey)
}

export function onlineCredential() {
  const existing = sessionStorage.getItem(credentialKey)
  if (existing) return existing
  const credential = createOnlineCredential()
  sessionStorage.setItem(credentialKey, credential)
  return credential
}

export function rememberRoom(id) {
  sessionStorage.setItem(roomKey, id)
  saveEntry(null)
}

export function forgetRoom() {
  saveEntry(null)
  sessionStorage.removeItem(roomKey)
  sessionStorage.removeItem(credentialKey)
}
