const rooms = '/api/online/rooms'

export function createOnlineCredential() {
  const bytes = crypto.getRandomValues(new Uint8Array(32))
  return btoa(String.fromCharCode(...bytes)).replaceAll('+', '-').replaceAll('/', '_').replace(/=+$/, '')
}

export async function onlineRequest(credential, suffix, payload, signal) {
  const response = await fetch(`${rooms}${suffix}`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${credential}`, 'Content-Type': 'application/json' },
    body: payload === undefined ? undefined : JSON.stringify(payload),
    signal,
  })
  const result = await response.json()
  if (!response.ok) {
    throw new Error(result.message || '目前無法連線，請稍後再試。')
  }
  return result
}

export function onlineCommand(credential, path, fields, operationId = crypto.randomUUID()) {
  return onlineRequest(credential, path, { ...fields, operationId })
}

const roomKey = 'connect-four-online-room'
const credentialKey = 'connect-four-online-credential'

export function savedOnlineRoom() {
  return sessionStorage.getItem(credentialKey) && sessionStorage.getItem(roomKey)
}

export function onlineCredential() {
  if (savedOnlineRoom()) return sessionStorage.getItem(credentialKey)
  const credential = createOnlineCredential()
  sessionStorage.setItem(credentialKey, credential)
  return credential
}

export function rememberRoom(id) {
  sessionStorage.setItem(roomKey, id)
}

export function forgetRoom() {
  sessionStorage.removeItem(roomKey)
  sessionStorage.removeItem(credentialKey)
}
