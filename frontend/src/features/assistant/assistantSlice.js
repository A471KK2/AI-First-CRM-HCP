import { createAsyncThunk, createSlice } from '@reduxjs/toolkit'
import { api } from '../../services/api.js'

export const askAssistant = createAsyncThunk('assistant/ask', async ({ message, hcpId }) =>
  api.askAssistant({ message, hcp_id: hcpId || null }),
)

const assistantSlice = createSlice({
  name: 'assistant',
  initialState: {
    messages: [],
    status: 'idle',
    error: null,
  },
  reducers: {
    addUserMessage(state, action) {
      state.messages.push({ role: 'user', content: action.payload })
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(askAssistant.pending, (state) => {
        state.status = 'loading'
        state.error = null
      })
      .addCase(askAssistant.fulfilled, (state, action) => {
        state.status = 'succeeded'
        state.messages.push({
          role: 'assistant',
          content: action.payload.answer,
          meta: `${action.payload.used_model} / ${action.payload.mode}`,
        })
      })
      .addCase(askAssistant.rejected, (state, action) => {
        state.status = 'failed'
        state.error = action.error.message
      })
  },
})

export const { addUserMessage } = assistantSlice.actions
export default assistantSlice.reducer

