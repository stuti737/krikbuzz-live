
import { useEffect, useRef, useState } from 'react'
import './App.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const WS_URL = import.meta.env.VITE_WS_URL ||
    (API_URL.startsWith('https://')
        ? API_URL.replace('https://', 'wss://')
        : API_URL.replace('http://', 'ws://'))
const MATCH_ID = 2

function App() {
  const [events, setEvents] = useState([])
  const [connection, setConnection] = useState('Connecting')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [token, setToken] = useState('')
  const [user, setUser] = useState(null)
  const [authMode, setAuthMode] = useState('login')
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [authMessage, setAuthMessage] = useState('')
  const [authLoading, setAuthLoading] = useState(false)

  const [selectedCategory, setSelectedCategory] = useState('')
  const [predictions, setPredictions] = useState([])
  const [leaderboard, setLeaderboard] = useState([])
  const [predictionMessage, setPredictionMessage] = useState('')
  const [predictionLoading, setPredictionLoading] = useState(false)

  const [fanMessages, setFanMessages] = useState([])
const [chatInput, setChatInput] = useState('')
const [chatStatus, setChatStatus] = useState('')
const [chatConnected, setChatConnected] = useState(false)

const chatSocketRef = useRef(null)
const lastChatMessageIdRef = useRef(0)

// Ask the Match
const [question, setQuestion] = useState('')
const [chatMessages, setChatMessages] = useState([])
const [chatLoading, setChatLoading] = useState(false)
const [chatError, setChatError] = useState('')

  const lastSequenceRef = useRef(0)

// Fan Chat connection and message history
useEffect(() => {
  if (!token || !user) return

  let socket
  let reconnectTimer
  let cancelled = false

  async function connectChat() {
    if (cancelled) return

    // Load previously saved messages
    try {
      const response = await fetch(
        `${API_URL}/api/matches/${MATCH_ID}/chat`
      )

      if (!response.ok) {
        throw new Error('Could not load chat history')
      }

      const history = await response.json()

      if (cancelled) return

      setFanMessages(history)

      lastChatMessageIdRef.current = history.reduce(
        (highest, message) =>
          Math.max(highest, message.id),
        0
      )

    } catch (error) {
      console.error('Chat history error:', error)
    }

    if (cancelled) return

    // Connect to live chat
    function openSocket() {
      if (cancelled) return

      socket = new WebSocket(
        `${WS_URL}/ws/chat/${MATCH_ID}`
      )

      chatSocketRef.current = socket

      socket.onopen = () => {
        socket.send(JSON.stringify({
          token,
          last_message_id: lastChatMessageIdRef.current
        }))

        setChatConnected(true)
        setChatStatus('Connected to fan chat')
      }

      socket.onmessage = (event) => {
        const data = JSON.parse(event.data)

        if (data.type === 'chat_message') {
          lastChatMessageIdRef.current = Math.max(
            lastChatMessageIdRef.current,
            data.id
          )

          setFanMessages(previous => {
            if (previous.some(item => item.id === data.id)) {
              return previous
            }

            return [...previous, data]
          })
        }

        if (data.type === 'error') {
          setChatStatus(data.message)
        }
      }

socket.onclose = (event) => {
  console.log('CHAT SOCKET CLOSED')
  console.log('Close code:', event.code)
  console.log('Close reason:', event.reason)
  console.log('Was clean:', event.wasClean)

  setChatConnected(false)

  if (!cancelled) {
    setChatStatus('Reconnecting...')

    reconnectTimer = setTimeout(
      openSocket,
      3000
    )
  }
}

socket.onerror = (event) => {
  console.error('CHAT SOCKET ERROR:', event)
  setChatConnected(false)
}

      socket.onerror = () => {
        setChatConnected(false)
      }
    }

    openSocket()
  }

  connectChat()

  return () => {
    cancelled = true
    clearTimeout(reconnectTimer)

    socket?.close()
    chatSocketRef.current = null

    setChatConnected(false)
  }

}, [token, user])

  // Restore saved login
  useEffect(() => {
    const savedToken = localStorage.getItem('krikbuzz_token')

    if (!savedToken) return

    setToken(savedToken)

    fetch(`${API_URL}/api/auth/me`, {
      headers: {
        Authorization: `Bearer ${savedToken}`
      }
    })
      .then(async (response) => {
        if (!response.ok) throw new Error('Session expired')
        return response.json()
      })
      .then(setUser)
      .catch(() => {
        localStorage.removeItem('krikbuzz_token')
        setToken('')
      })
  }, [])

  // Live match connection
  useEffect(() => {
    let socket
    let reconnectTimer
    let retryDelay = 1000
    let stopped = false

    async function startLiveMatch() {
      try {
        setLoading(true)
        setError('')

        const response = await fetch(
          `${API_URL}/api/matches/${MATCH_ID}/events?after_sequence=0`
        )

        if (!response.ok) {
          throw new Error('Could not load match events.')
        }

        const savedEvents = await response.json()

        if (stopped) return

        setEvents(savedEvents)

        lastSequenceRef.current = savedEvents.reduce(
          (highest, event) =>
            Math.max(highest, event.sequence_number),
          0
        )

        setLoading(false)
        connectWebSocket()

      } catch (err) {
        if (stopped) return
        setError(err.message)
        setLoading(false)
      }
    }

    function connectWebSocket() {
      if (stopped) return

      setConnection('Connecting')

      socket = new WebSocket(
        `${WS_URL}/ws/matches/${MATCH_ID}`
      )

      socket.onopen = () => {
        retryDelay = 1000

        socket.send(JSON.stringify({
          last_sequence: lastSequenceRef.current
        }))

        setConnection('Live')
      }

      
socket.onmessage = (message) => {
  try {
    const event = JSON.parse(message.data)

    // Handle AI commentary updates separately
    if (event.type === 'commentary_update') {
      setEvents((previousEvents) =>
        previousEvents.map((item) =>
          item.sequence_number === event.sequence_number
            ? { ...item, commentary: event.commentary }
            : item
        )
      )

      return
    }

    // Handle normal ball events
    setEvents((previousEvents) => {
      if (
        previousEvents.some(
          (item) =>
            item.sequence_number === event.sequence_number
        )
      ) {
        return previousEvents
      }

      lastSequenceRef.current = Math.max(
        lastSequenceRef.current,
        event.sequence_number
      )

      return [...previousEvents, event].sort(
        (a, b) =>
          a.sequence_number - b.sequence_number
      )
    })

  } catch {
    console.error('Invalid WebSocket event received')
  }
}


      socket.onclose = () => {
        if (stopped) return

        setConnection('Disconnected')

        reconnectTimer = setTimeout(
          connectWebSocket,
          retryDelay
        )

        retryDelay = Math.min(retryDelay * 2, 10000)
      }

      socket.onerror = () => socket.close()
    }

    startLiveMatch()

    return () => {
      stopped = true
      clearTimeout(reconnectTimer)
      if (socket) socket.close()
    }
  }, [])

  // Match calculations
  const inningsEvents = events.filter(
    (event) => event.innings === 1
  )

  const totalRuns = inningsEvents.reduce(
    (total, event) => total + event.runs + event.extras,
    0
  )

  const wickets = inningsEvents.filter(
    (event) => event.is_wicket
  ).length

  const legalBalls = inningsEvents.filter(
    (event) => event.is_legal_ball
  ).length

  const overs =
    `${Math.floor(legalBalls / 6)}.${legalBalls % 6}`

  const recentEvents = [...inningsEvents].reverse().slice(0, 6)

  // Find the next over accepting predictions
  const currentOver = Math.floor(legalBalls / 6)

  const currentOverStarted = inningsEvents.some(
    (event) => event.over_number === currentOver
  )

  const nextPredictionOver = currentOverStarted
    ? currentOver + 1
    : currentOver

  // Authentication
  async function handleAuth(event) {
    event.preventDefault()
    setAuthLoading(true)
    setAuthMessage('')

    try {
      const endpoint = authMode === 'login'
        ? '/api/auth/login'
        : '/api/auth/signup'

      const payload = authMode === 'login'
        ? { email, password }
        : { username, email, password }

      const response = await fetch(`${API_URL}${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || 'Authentication failed'
        )
      }

      if (authMode === 'signup') {
        setAuthMessage('Account created! Please log in.')
        setAuthMode('login')
        setPassword('')
      } else {
        localStorage.setItem(
          'krikbuzz_token',
          data.access_token
        )

        setToken(data.access_token)

        const profileResponse = await fetch(
          `${API_URL}/api/auth/me`,
          {
            headers: {
              Authorization: `Bearer ${data.access_token}`
            }
          }
        )

        if (!profileResponse.ok) {
          throw new Error('Could not load your profile')
        }

        const profile = await profileResponse.json()
        setUser(profile)
        setAuthMessage('Login successful!')
      }

    } catch (err) {
      setAuthMessage(err.message)
    } finally {
      setAuthLoading(false)
    }
  }

  function logout() {
    localStorage.removeItem('krikbuzz_token')
    setToken('')
    setUser(null)
    setPredictions([])
    setLeaderboard([])
    setPredictionMessage('')
  }

  // Load predictions and leaderboard
  useEffect(() => {
    if (!token) return

    async function loadPredictionData() {
      const headers = {
        Authorization: `Bearer ${token}`
      }

      try {
        const [predictionResponse, leaderboardResponse] =
          await Promise.all([
            fetch(
              `${API_URL}/api/matches/${MATCH_ID}/predictions/me?innings=1`,
              { headers }
            ),
            fetch(
              `${API_URL}/api/matches/${MATCH_ID}/leaderboard`,
              { headers }
            )
          ])

        if (predictionResponse.ok) {
          setPredictions(await predictionResponse.json())
        }

        if (leaderboardResponse.ok) {
          setLeaderboard(await leaderboardResponse.json())
        }

      } catch (err) {
        console.error('Could not load prediction data:', err)
      }
    }

    loadPredictionData()
  }, [token])

  // Submit prediction
  async function submitPrediction() {
    if (!selectedCategory || !token) return

    setPredictionLoading(true)
    setPredictionMessage('')

    try {
      const response = await fetch(
        `${API_URL}/api/matches/${MATCH_ID}/predictions`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`
          },
          body: JSON.stringify({
            innings: 1,
            over_number: nextPredictionOver,
            predicted_category: selectedCategory
          })
        }
      )

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || 'Could not submit prediction'
        )
      }

      setPredictions((previous) => [...previous, data])
      setSelectedCategory('')
      setPredictionMessage('Prediction submitted successfully!')

    } catch (err) {
      setPredictionMessage(err.message)
    } finally {
      setPredictionLoading(false)
    }
  }


// Ask the Match
async function askMatchQuestion(event) {
  event.preventDefault()

  const trimmedQuestion = question.trim()

  if (!trimmedQuestion || !token) return

  setChatLoading(true)
  setChatError('')

  try {
    const response = await fetch(
      `${API_URL}/api/matches/${MATCH_ID}/ask`,
      {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          question: trimmedQuestion
        })
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(
        data.detail || 'Could not get an answer'
      )
    }

    setChatMessages(previous => [
      ...previous,
      {
        question: trimmedQuestion,
        answer: data.answer
      }
    ])

    setQuestion('')

  } catch (err) {
    setChatError(err.message)

  } finally {
    setChatLoading(false)
  }
}

  const sendChatMessage = (event) => {
  event.preventDefault()

  const message = chatInput.trim()

  if (!message) return

  if (!chatSocketRef.current ||
      chatSocketRef.current.readyState !== WebSocket.OPEN) {
    setChatStatus('Chat is disconnected. Please wait.')
    return
  }

console.log('Sending chat message:', message)

chatSocketRef.current.send(JSON.stringify({
  message
}))

console.log('WebSocket message sent')

  setChatInput('')
}

  const alreadyPredicted = predictions.some(
    (prediction) =>
      prediction.over_number === nextPredictionOver
  )

  const totalPoints = predictions.reduce(
    (total, prediction) => total + prediction.points,
    0
  )

  return (
    <div className="app">
      <header className="navbar">
        <div className="brand">
          <span className="brand-icon">K</span>
          <span>KRIK<span>BUZZ</span></span>
        </div>

        <div className="nav-right">
          {user ? (
            <div className="user-nav">
              <span>Hi, {user.username}</span>
              <button onClick={logout}>Logout</button>
            </div>
          ) : (
            <span className="live-indicator">
              <span className="live-dot"></span>
              LIVE MATCH CENTRE
            </span>
          )}
        </div>
      </header>

      <main className="container">
        <section className="match-banner">
          <div className="match-label">
            INTERNATIONAL CRICKET
          </div>

          <h1>India <span>VS</span> Australia</h1>
          <p>Green Park Stadium, Kanpur</p>

          <div className="innings-label">
            FIRST INNINGS
          </div>
        </section>

        <section className="score-card">
          <div className="score-top">
            <div>
              <p className="section-label">INDIA SCORE</p>

              <div className="score">
                {totalRuns}<span>/{wickets}</span>
              </div>

              <p className="overs">Overs: {overs}</p>
            </div>

            <div className="connection">
              <span className={`connection-dot ${
                connection === 'Live' ? 'connected' : ''
              }`}></span>
              {connection}
            </div>
          </div>

          <div className="score-footer">
            <div>
              <span className="stat-label">TOTAL BALLS</span>
              <strong>{inningsEvents.length}</strong>
            </div>

            <div>
              <span className="stat-label">LAST SEQUENCE</span>
              <strong>{lastSequenceRef.current}</strong>
            </div>
          </div>
        </section>

        <section className="content-grid">
          <div className="panel">
            <div className="panel-heading">
              <div>
                <h2>Ball-by-ball</h2>
                <p>Live delivery updates</p>
              </div>
              <span className="live-tag">LIVE</span>
            </div>

            {loading ? (
              <p className="message">Loading match events...</p>
            ) : error ? (
              <p className="message error">{error}</p>
            ) : inningsEvents.length === 0 ? (
              <p className="message">
                No balls have been recorded yet.
              </p>
            ) : (
              <div className="event-list">
                {recentEvents.map((event) => (
                  <div className="event" key={event.sequence_number}>
                    <div className="event-number">
                      {event.over_number}.{event.ball_number}
                    </div>

                    <div className="event-details">
                      <strong>{event.batter}</strong>
                      <p>{event.commentary || 'Ball recorded'}</p>
                    </div>

                    <div className={`runs ${
                      event.is_wicket
                        ? 'wicket'
                        : event.runs >= 4
                          ? 'boundary'
                          : ''
                    }`}>
                      {event.is_wicket
                        ? 'W'
                        : event.runs + event.extras}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="panel match-info">
            <h2>Match Information</h2>

            <div className="info-row">
              <span>Batting team</span>
              <strong>India</strong>
            </div>
            <div className="info-row">
              <span>Bowling team</span>
              <strong>Australia</strong>
            </div>
            <div className="info-row">
              <span>Venue</span>
              <strong>Green Park</strong>
            </div>
            <div className="info-row">
              <span>Match ID</span>
              <strong>#{MATCH_ID}</strong>
            </div>
            <div className="info-row">
              <span>Connection</span>
              <strong>{connection}</strong>
            </div>
          </div>
        </section>

        {/* Prediction and leaderboard section */}
        <section className="game-section">
          <div className="game-heading">
            <div>
              <span className="section-label">PLAY ALONG</span>
              <h2>Predict the Over</h2>
              <p>Predict how many runs India will score in the next over.</p>
            </div>
            <div className="game-icon">🏏</div>
          </div>

          {!user ? (
            <div className="auth-panel">
              <h3>
                {authMode === 'login'
                  ? 'Welcome back!'
                  : 'Create your account'}
              </h3>

              <p className="muted">
                Log in to make predictions and compete on the leaderboard.
              </p>

              <form onSubmit={handleAuth}>
                {authMode === 'signup' && (
                  <input
                    type="text"
                    placeholder="Username"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                    minLength={3}
                    maxLength={50}
                    required
                  />
                )}

                <input
                  type="email"
                  placeholder="Email address"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  required
                />

                <input
                  type="password"
                  placeholder="Password (minimum 8 characters)"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  minLength={authMode === 'signup' ? 8 : undefined}
                  required
                />

                <button
                  className="primary-button"
                  type="submit"
                  disabled={authLoading}
                >
                  {authLoading
                    ? 'Please wait...'
                    : authMode === 'login'
                      ? 'Login'
                      : 'Create Account'}
                </button>
              </form>

              {authMessage && (
                <p className="feedback">{authMessage}</p>
              )}

              <p className="auth-switch">
                {authMode === 'login'
                  ? "Don't have an account?"
                  : 'Already have an account?'}
                {' '}
                <button
                  type="button"
                  onClick={() => {
                    setAuthMode(
                      authMode === 'login' ? 'signup' : 'login'
                    )
                    setAuthMessage('')
                  }}
                >
                  {authMode === 'login' ? 'Sign up' : 'Login'}
                </button>
              </p>
            </div>
          ) : (
            <>
              <div className="prediction-layout">
                <div className="prediction-panel">
                  <div className="prediction-topline">
                    <span className="section-label">
                      UPCOMING OVER
                    </span>
                    <span className="over-number">
                      Over {nextPredictionOver + 1}
                    </span>
                  </div>

                  <h3>How many runs will be scored?</h3>

                  <div className="category-options">
                    {['0-5', '6-10', '11+'].map((category) => (
                      <button
                        key={category}
                        className={`category-button ${
                          selectedCategory === category ? 'selected' : ''
                        }`}
                        onClick={() => setSelectedCategory(category)}
                        disabled={alreadyPredicted}
                      >
                        <strong>{category}</strong>
                        <span>runs</span>
                      </button>
                    ))}
                  </div>

                  <button
                    className="primary-button submit-prediction"
                    onClick={submitPrediction}
                    disabled={
                      !selectedCategory ||
                      predictionLoading ||
                      alreadyPredicted
                    }
                  >
                    {predictionLoading
                      ? 'Submitting...'
                      : alreadyPredicted
                        ? 'Prediction Locked'
                        : 'Submit Prediction'}
                  </button>

                  {predictionMessage && (
                    <p className="feedback">{predictionMessage}</p>
                  )}

                  {alreadyPredicted && (
                    <p className="muted">
                      You have already predicted this over.
                    </p>
                  )}
                </div>

                <div className="points-card">
                  <span className="section-label">YOUR POINTS</span>
                  <strong>{totalPoints}</strong>
                  <span className="muted">
                    From {predictions.length} predictions
                  </span>
                </div>
              </div>

              <div className="prediction-history">
                <h3>Your Prediction History</h3>

                {predictions.length === 0 ? (
                  <p className="muted">
                    Your predictions will appear here.
                  </p>
                ) : (
                  <div className="history-list">
                    {[...predictions].reverse().map((prediction) => (
                      <div
                        className="history-row"
                        key={prediction.id}
                      >
                        <span>
                          Over {prediction.over_number + 1}
                        </span>
                        <strong>{prediction.predicted_category}</strong>
                        <span>
                          {prediction.actual_category
                            ? `Actual: ${prediction.actual_category}`
                            : 'Awaiting result'}
                        </span>
                        <strong className="history-points">
                          {prediction.points} pts
                        </strong>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </>
          )}
        </section>

        {/* Leaderboard */}
        <section className="game-section leaderboard-section">
          <div className="game-heading">
            <div>
              <span className="section-label">COMPETE</span>
              <h2>Match Leaderboard</h2>
              <p>Top predictors in this match.</p>
            </div>
            <div className="game-icon">🏆</div>
          </div>

          {!user ? (
            <p className="muted">
              Login to view the match leaderboard.
            </p>
          ) : leaderboard.length === 0 ? (
            <p className="muted">
              No leaderboard entries yet. Be the first to predict!
            </p>
          ) : (
            <div className="leaderboard-list">
              <div className="leaderboard-row leaderboard-header">
                <span>Rank</span>
                <span>Player</span>
                <span>Predictions</span>
                <span>Points</span>
              </div>

              {leaderboard.map((entry) => (
                <div
                  className={`leaderboard-row ${
                    entry.user_id === user.id ? 'my-rank' : ''
                  }`}
                  key={entry.user_id}
                >
                  <strong>#{entry.rank}</strong>
                  <strong>
                    {entry.username}
                    {entry.user_id === user.id ? ' (You)' : ''}
                  </strong>
                  <span>{entry.predictions_made}</span>
                  <strong className="history-points">
                    {entry.total_points}
                  </strong>
                </div>
              ))}
            </div>
          )}
        </section>

                {/* Ask the Match */}
        <section className="game-section ask-match-section">
          <div className="game-heading">
            <div>
              <span className="section-label">AI CRICKET ASSISTANT</span>
              <h2>Ask the Match</h2>
              <p>Ask questions about the live match and get AI-powered answers.</p>
            </div>
            <div className="game-icon">🤖</div>
          </div>

          {!user ? (
            <p className="muted">
              Please log in to use Ask the Match.
            </p>
          ) : (
            <>
              <div className="chat-messages">
                {chatMessages.length === 0 ? (
                  <p className="muted">
                    Try asking: "How many runs has India scored?"
                  </p>
                ) : (
                  chatMessages.map((message, index) => (
                    <div className="chat-message" key={index}>
                      <div className="chat-question">
                        <strong>You</strong>
                        <p>{message.question}</p>
                      </div>

                      <div className="chat-answer">
                        <strong>Krikbuzz AI</strong>
                        <p>{message.answer}</p>
                      </div>
                    </div>
                  ))
                )}
              </div>

              <form
                className="chat-form"
                onSubmit={askMatchQuestion}
              >
                <input
                  type="text"
                  placeholder="Ask something about this match..."
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  maxLength={500}
                  required
                />

                <button
                  type="submit"
                  className="primary-button"
                  disabled={chatLoading || !question.trim()}
                >
                  {chatLoading ? 'Thinking...' : 'Ask AI'}
                </button>
              </form>

              {chatError && (
                <p className="feedback">{chatError}</p>
              )}
            </>
          )}
            </section>

    {/* FAN CHAT */}
    <section className="game-section chat-section">
      <div className="game-heading">
        <div>
          <span className="section-label">COMMUNITY</span>
          <h2>Live Fan Chat</h2>
          <p>Connect with fans and discuss the match in real time.</p>
        </div>
        <div className="game-icon">💬</div>
      </div>

      <div className="chat-heading-status">
        <span className={chatConnected ? 'live-status' : 'offline-status'}>
          {chatConnected ? '● LIVE CONNECTED' : '● CONNECTING'}
        </span>
      </div>

      <p className="chat-status">{chatStatus}</p>

      <div className="fan-chat-messages">
        {fanMessages.length === 0 ? (
          <p className="muted">
            No messages yet. Start the conversation!
          </p>
        ) : (
          fanMessages.map((item) => (
            <div className="fan-chat-message" key={item.id}>
              <strong>{item.username}</strong>
              <p>{item.message}</p>
            </div>
          ))
        )}
      </div>

      {!user ? (
        <p className="muted">Login to join the conversation.</p>
      ) : (
        <form className="fan-chat-form" onSubmit={sendChatMessage}>
          <input
            type="text"
            placeholder="Type your message..."
            value={chatInput}
            onChange={(e) => setChatInput(e.target.value)}
            maxLength={500}
            required
          />

          <button type="submit" disabled={!chatConnected || !chatInput.trim()}>
            Send Message
          </button>
        </form>
      )}
    </section>

        <footer>
          KRIKBUZZ LIVE · REAL-TIME CRICKET EXPERIENCE
        </footer>
      </main>
    </div>
  )
}

export default App
