export function createGameApi(fetcher) {
  async function request(path, options) {
    const response = await fetcher(path, options)
    const body = await response.json()
    if (!response.ok) {
      const error = new Error(body.message)
      error.code = body.code
      throw error
    }
    return body
  }

  function postJson(path, payload) {
    return request(path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    })
  }

  function createGame(mode) {
    return postJson('/api/games', { mode })
  }

  function getGame(gameId) {
    return request(`/api/games/${gameId}`)
  }

  function playMove(gameId, column, expectedTurnNumber) {
    return postJson(`/api/games/${gameId}/moves`, { column, expectedTurnNumber })
  }

  return { createGame, getGame, playMove }
}
