import React, { useEffect, useMemo, useState } from 'react'
import { useDispatch, useSelector } from 'react-redux'
import { askAssistant, addUserMessage } from './features/assistant/assistantSlice.js'
import {
  addHcp,
  addInteraction,
  completeTask,
  fetchHcpDetail,
  fetchHcps,
  fetchTasks,
  setQuery,
} from './features/crm/crmSlice.js'

const today = () => new Date().toISOString().slice(0, 10)
const nowTime = () => new Date().toTimeString().slice(0, 5)

const emptyHcp = {
  name: '',
  specialty: '',
  organization: '',
  city: '',
  email: '',
  phone: '',
  priority: 'medium',
  notes: '',
}

const emptyInteraction = {
  hcp_id: '',
  hcp_name: '',
  type: 'meeting',
  subject: '',
  summary: '',
  occurred_on: today(),
  occurred_at: nowTime(),
  attendees: '',
  materials_shared: '',
  samples_distributed: '',
  sentiment: 'neutral',
  outcomes: '',
  follow_up_actions: '',
}

function App() {
  const dispatch = useDispatch()
  const { hcps, selectedHcp, tasks, query, status, detailStatus, error } = useSelector((state) => state.crm)
  const assistant = useSelector((state) => state.assistant)
  const [hcpForm, setHcpForm] = useState(emptyHcp)
  const [interaction, setInteraction] = useState(emptyInteraction)
  const [logInput, setLogInput] = useState(
    'Today I met with Dr. Ananya Rao and discussed patient adherence. The sentiment was positive, and I shared the adherence pilot outline.',
  )
  const [logStatus, setLogStatus] = useState('')

  useEffect(() => {
    dispatch(fetchHcps())
    dispatch(fetchTasks())
  }, [dispatch])

  useEffect(() => {
    if (selectedHcp && !interaction.hcp_id) {
      setInteraction((current) => ({
        ...current,
        hcp_id: selectedHcp.id,
        hcp_name: selectedHcp.name,
      }))
    }
  }, [selectedHcp, interaction.hcp_id])

  const metrics = useMemo(() => {
    const highPriority = hcps.filter((hcp) => hcp.priority === 'high').length
    const openTasks = tasks.filter((task) => task.status === 'open').length
    return { total: hcps.length, highPriority, openTasks }
  }, [hcps, tasks])

  function selectHcp(id) {
    dispatch(fetchHcpDetail(id))
    const hcp = hcps.find((item) => item.id === id)
    if (hcp) {
      setInteraction((current) => ({ ...current, hcp_id: hcp.id, hcp_name: hcp.name }))
    }
  }

  function submitHcp(event) {
    event.preventDefault()
    dispatch(addHcp(hcpForm)).then((result) => {
      if (!result.error) {
        setHcpForm(emptyHcp)
        dispatch(fetchTasks())
      }
    })
  }

  function selectInteractionHcp(name) {
    const hcp = hcps.find((item) => item.name.toLowerCase() === name.toLowerCase())
    setInteraction((current) => ({
      ...current,
      hcp_name: name,
      hcp_id: hcp?.id || current.hcp_id,
    }))
    if (hcp) {
      dispatch(fetchHcpDetail(hcp.id))
    }
  }

  function resetInteraction() {
    setInteraction({
      ...emptyInteraction,
      hcp_id: selectedHcp?.id || '',
      hcp_name: selectedHcp?.name || '',
      occurred_on: today(),
      occurred_at: nowTime(),
    })
  }

  function submitInteraction(event) {
    event.preventDefault()
    if (!interaction.hcp_id) {
      setLogStatus('Select a valid HCP before saving this interaction.')
      return
    }
    const payload = {
      type: interaction.type,
      subject: interaction.subject,
      summary: interaction.summary,
      occurred_on: interaction.occurred_on,
      occurred_at: interaction.occurred_at,
      attendees: interaction.attendees,
      materials_shared: interaction.materials_shared,
      samples_distributed: interaction.samples_distributed,
      sentiment: interaction.sentiment,
      outcomes: interaction.outcomes,
      follow_up_actions: interaction.follow_up_actions,
    }
    dispatch(addInteraction({ hcpId: interaction.hcp_id, payload })).then((result) => {
      if (!result.error) {
        setLogStatus('Interaction logged successfully.')
        resetInteraction()
        dispatch(fetchHcpDetail(interaction.hcp_id))
      } else {
        setLogStatus(result.error.message || 'Could not save interaction.')
      }
    })
  }

  function inferInteractionFromText(text) {
    const hcpMatch = text.match(/Dr\.?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?/i)
    const hcpName = hcpMatch?.[0].replace(/^dr\b/i, 'Dr.').replace(/\s+/g, ' ') || selectedHcp?.name || ''
    const matchedHcp =
      hcps.find((hcp) => hcp.name.toLowerCase() === hcpName.toLowerCase()) ||
      hcps.find((hcp) => hcp.name.toLowerCase().includes(hcpName.toLowerCase().replace('dr. ', '')))

    const lower = text.toLowerCase()
    const sentiment = lower.includes('negative')
      ? 'negative'
      : lower.includes('neutral')
        ? 'neutral'
        : lower.includes('positive')
          ? 'positive'
          : 'neutral'
    const materials = lower.includes('brochure')
      ? 'Brochures'
      : lower.includes('outline')
        ? 'Adherence pilot outline'
        : lower.includes('evidence')
          ? 'Evidence brief'
          : ''
    const topicMatch = text.match(/discussed\s+(.+?)(?:\.|,| and the sentiment| the sentiment|$)/i)
    const topic = topicMatch?.[1]?.trim() || 'HCP engagement discussion'

    return {
      hcp_id: matchedHcp?.id || selectedHcp?.id || '',
      hcp_name: matchedHcp?.name || hcpName,
      type: lower.includes('call') ? 'call' : lower.includes('email') ? 'email' : 'meeting',
      subject: topic.length > 2 ? topic : 'HCP interaction',
      summary: text.trim(),
      occurred_on: lower.includes('today') ? today() : interaction.occurred_on,
      occurred_at: nowTime(),
      attendees: matchedHcp?.name || hcpName,
      materials_shared: materials,
      samples_distributed: '',
      sentiment,
      outcomes: sentiment === 'positive' ? 'Positive engagement captured from interaction summary.' : '',
      follow_up_actions: 'Suggest a specific follow-up action based on this interaction.',
    }
  }

  function submitLogAssistant(event) {
    event.preventDefault()
    if (!logInput.trim()) return
    const inferred = inferInteractionFromText(logInput)
    setInteraction(inferred)
    dispatch(addUserMessage(logInput))

    if (!inferred.hcp_id) {
      setLogStatus('AI filled the form, but the HCP name did not match an existing profile. Select an HCP before saving.')
      setLogInput('')
      return
    }

    const payload = {
      type: inferred.type,
      subject: inferred.subject,
      summary: inferred.summary,
      occurred_on: inferred.occurred_on,
      occurred_at: inferred.occurred_at,
      attendees: inferred.attendees,
      materials_shared: inferred.materials_shared,
      samples_distributed: inferred.samples_distributed,
      sentiment: inferred.sentiment,
      outcomes: inferred.outcomes,
      follow_up_actions: inferred.follow_up_actions,
    }

    dispatch(addInteraction({ hcpId: inferred.hcp_id, payload })).then((result) => {
      if (!result.error) {
        dispatch(fetchHcpDetail(inferred.hcp_id))
        setLogStatus(
          'Interaction logged successfully. HCP name, date, sentiment, topics, and materials were populated from your summary.',
        )
        dispatch(
          askAssistant({
            message: `Suggest a follow-up action for this interaction: ${logInput}`,
            hcpId: inferred.hcp_id,
          }),
        )
      } else {
        setLogStatus(result.error.message || 'AI filled the form, but saving failed.')
      }
    })
    setLogInput('')
  }

  function runSearch(event) {
    event.preventDefault()
    dispatch(fetchHcps(query))
  }

  return (
    <main className="shell">
      <aside className="sidebar">
        <div>
          <p className="eyebrow">AI First CRM</p>
          <h1>HCP Command Center</h1>
        </div>
        <form className="search" onSubmit={runSearch}>
          <input value={query} onChange={(event) => dispatch(setQuery(event.target.value))} placeholder="Search HCPs" />
          <button type="submit">Search</button>
        </form>
        <div className="hcp-list">
          {status === 'loading' && <p className="muted">Loading HCPs...</p>}
          {hcps.map((hcp) => (
            <button
              className={`hcp-row ${selectedHcp?.id === hcp.id ? 'active' : ''}`}
              key={hcp.id}
              onClick={() => selectHcp(hcp.id)}
              type="button"
            >
              <strong>{hcp.name}</strong>
              <span>{hcp.specialty}</span>
              <small>{hcp.organization}</small>
            </button>
          ))}
        </div>
      </aside>

      <section className="workspace">
        <header className="topbar">
          <Metric value={metrics.total} label="HCPs" />
          <Metric value={metrics.highPriority} label="High priority" />
          <Metric value={metrics.openTasks} label="Open tasks" />
        </header>

        {error && <div className="alert">{error}</div>}

        <div className="interaction-layout">
          <section className="panel interaction-panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">Interaction Details</p>
                <h2>Log HCP Interaction</h2>
              </div>
              {detailStatus === 'loading' && <span className="pill">Loading</span>}
            </div>

            <form className="interaction-form" onSubmit={submitInteraction}>
              <div className="form-grid two">
                <Field label="HCP Name">
                  <input
                    list="hcp-options"
                    value={interaction.hcp_name}
                    onChange={(event) => selectInteractionHcp(event.target.value)}
                    placeholder="Search or select HCP..."
                    required
                  />
                  <datalist id="hcp-options">
                    {hcps.map((hcp) => (
                      <option key={hcp.id} value={hcp.name} />
                    ))}
                  </datalist>
                </Field>
                <Field label="Interaction Type">
                  <select
                    value={interaction.type}
                    onChange={(event) => setInteraction({ ...interaction, type: event.target.value })}
                  >
                    <option value="meeting">Meeting</option>
                    <option value="call">Call</option>
                    <option value="email">Email</option>
                    <option value="note">Note</option>
                  </select>
                </Field>
                <Field label="Date">
                  <input
                    type="date"
                    value={interaction.occurred_on}
                    onChange={(event) => setInteraction({ ...interaction, occurred_on: event.target.value })}
                  />
                </Field>
                <Field label="Time">
                  <input
                    type="time"
                    value={interaction.occurred_at}
                    onChange={(event) => setInteraction({ ...interaction, occurred_at: event.target.value })}
                  />
                </Field>
              </div>

              <Field label="Attendees">
                <input
                  value={interaction.attendees}
                  onChange={(event) => setInteraction({ ...interaction, attendees: event.target.value })}
                  placeholder="Enter names or search..."
                />
              </Field>

              <Field label="Topics Discussed">
                <textarea
                  value={interaction.subject}
                  onChange={(event) => setInteraction({ ...interaction, subject: event.target.value })}
                  placeholder="Enter key discussion points..."
                  required
                />
              </Field>

              <button className="link-button" type="button">
                Summarize from Voice Note (Requires Consent)
              </button>

              <h3>Materials Shared / Samples Distributed</h3>
              <div className="form-grid two">
                <Field label="Materials Shared">
                  <input
                    value={interaction.materials_shared}
                    onChange={(event) => setInteraction({ ...interaction, materials_shared: event.target.value })}
                    placeholder="No materials added."
                  />
                </Field>
                <Field label="Samples Distributed">
                  <input
                    value={interaction.samples_distributed}
                    onChange={(event) => setInteraction({ ...interaction, samples_distributed: event.target.value })}
                    placeholder="No samples added."
                  />
                </Field>
              </div>

              <Field label="Observed/Inferred HCP Sentiment">
                <div className="segmented">
                  {['positive', 'neutral', 'negative'].map((sentiment) => (
                    <label key={sentiment}>
                      <input
                        checked={interaction.sentiment === sentiment}
                        name="sentiment"
                        onChange={() => setInteraction({ ...interaction, sentiment })}
                        type="radio"
                      />
                      <span>{sentiment}</span>
                    </label>
                  ))}
                </div>
              </Field>

              <Field label="Outcomes">
                <textarea
                  value={interaction.outcomes}
                  onChange={(event) => setInteraction({ ...interaction, outcomes: event.target.value })}
                  placeholder="Key outcomes or agreements..."
                />
              </Field>

              <Field label="Follow-up Actions">
                <textarea
                  value={interaction.follow_up_actions}
                  onChange={(event) => setInteraction({ ...interaction, follow_up_actions: event.target.value })}
                  placeholder="Next action, owner, or timing..."
                />
              </Field>

              <Field label="Internal Summary">
                <textarea
                  value={interaction.summary}
                  onChange={(event) => setInteraction({ ...interaction, summary: event.target.value })}
                  placeholder="Interaction narrative for CRM history..."
                  required
                />
              </Field>

              {logStatus && <div className={logStatus.includes('successfully') ? 'success' : 'notice'}>{logStatus}</div>}

              <button type="submit">Save interaction</button>
            </form>
          </section>

          <aside className="panel ai-log-panel">
            <p className="eyebrow">AI Assistant</p>
            <p className="muted">Log interaction details here via chat</p>
            <div className="hint">
              Log interaction details here, for example, “Met Dr. Ananya Rao, discussed adherence, positive sentiment,
              shared pilot outline.”
            </div>

            <div className="chat">
              {assistant.messages.map((message, index) => (
                <div className={`message ${message.role}`} key={`${message.role}-${index}`}>
                  <p>{message.content}</p>
                  {message.meta && <small>{message.meta}</small>}
                </div>
              ))}
              {logStatus.includes('successfully') && (
                <div className="message success-message">
                  <p>
                    Interaction logged successfully. The details were automatically populated based on your summary.
                    Would you like a specific follow-up action, such as scheduling a meeting?
                  </p>
                </div>
              )}
            </div>

            <form className="ai-log-form" onSubmit={submitLogAssistant}>
              <textarea
                value={logInput}
                onChange={(event) => setLogInput(event.target.value)}
                placeholder="Describe interaction..."
              />
              <button type="submit">AI Log</button>
            </form>
          </aside>
        </div>

        <div className="grid secondary-grid">
          <section className="panel primary-panel">
            <div className="panel-heading">
              <div>
                <p className="eyebrow">Profile</p>
                <h2>{selectedHcp?.name || 'Select an HCP'}</h2>
              </div>
              {selectedHcp?.priority && <span className={`pill ${selectedHcp.priority}`}>{selectedHcp.priority}</span>}
            </div>
            {selectedHcp ? (
              <>
                <div className="profile-grid">
                  <Detail label="Specialty" value={selectedHcp.specialty} />
                  <Detail label="Organization" value={selectedHcp.organization} />
                  <Detail label="City" value={selectedHcp.city} />
                  <Detail label="Email" value={selectedHcp.email} />
                  <Detail label="Phone" value={selectedHcp.phone} />
                </div>
                <p className="notes">{selectedHcp.notes}</p>
                <h3>Interactions</h3>
                <div className="timeline">
                  {(selectedHcp.interactions || []).map((item) => (
                    <article key={item.id} className="timeline-item">
                      <span>
                        {item.occurred_on} {item.occurred_at}
                      </span>
                      <strong>{item.subject}</strong>
                      <p>{item.summary}</p>
                      {(item.sentiment || item.materials_shared) && (
                        <small>
                          Sentiment: {item.sentiment || 'neutral'}
                          {item.materials_shared ? ` | Materials: ${item.materials_shared}` : ''}
                        </small>
                      )}
                    </article>
                  ))}
                </div>
              </>
            ) : (
              <p className="muted">Choose a profile from the left to inspect CRM context.</p>
            )}
          </section>

          <section className="panel">
            <p className="eyebrow">Open Tasks</p>
            <div className="task-list">
              {tasks.map((task) => (
                <article key={task.id} className={`task ${task.status}`}>
                  <div>
                    <strong>{task.title}</strong>
                    <span>{task.due_date}</span>
                  </div>
                  {task.status === 'open' && (
                    <button type="button" onClick={() => dispatch(completeTask(task.id))}>
                      Done
                    </button>
                  )}
                </article>
              ))}
            </div>
          </section>

          <section className="panel create-panel">
            <p className="eyebrow">New HCP</p>
            <form className="stack-form" onSubmit={submitHcp}>
              {Object.keys(emptyHcp).map((field) =>
                field === 'priority' ? (
                  <select
                    key={field}
                    value={hcpForm[field]}
                    onChange={(event) => setHcpForm({ ...hcpForm, [field]: event.target.value })}
                  >
                    <option value="low">Low priority</option>
                    <option value="medium">Medium priority</option>
                    <option value="high">High priority</option>
                  </select>
                ) : field === 'notes' ? (
                  <textarea
                    key={field}
                    value={hcpForm[field]}
                    onChange={(event) => setHcpForm({ ...hcpForm, [field]: event.target.value })}
                    placeholder="Notes"
                  />
                ) : (
                  <input
                    key={field}
                    type={field === 'email' ? 'email' : field === 'phone' ? 'tel' : 'text'}
                    value={hcpForm[field]}
                    onChange={(event) => setHcpForm({ ...hcpForm, [field]: event.target.value })}
                    placeholder={field.charAt(0).toUpperCase() + field.slice(1)}
                    required
                  />
                ),
              )}
              <button type="submit">Create HCP</button>
            </form>
          </section>
        </div>
      </section>
    </main>
  )
}

function Field({ label, children }) {
  return (
    <label className="field">
      <span>{label}</span>
      {children}
    </label>
  )
}

function Metric({ value, label }) {
  return (
    <div className="metric">
      <span>{value}</span>
      <p>{label}</p>
    </div>
  )
}

function Detail({ label, value }) {
  return (
    <div className="detail">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  )
}

export default App
