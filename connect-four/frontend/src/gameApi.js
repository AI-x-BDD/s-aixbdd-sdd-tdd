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

  function createGame(mode) {
    return request('/api/games', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ mode }),
    })
  }

  function getGame(gameId) {
    return request(`/api/games/${gameId}`)
  }

  function playMove(gameId, column, expectedTurnNumber) {
    return request(`/api/games/${gameId}/moves`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ column, expectedTurnNumber }),
    })
  }

  return { createGame, getGame, playMove }
}
