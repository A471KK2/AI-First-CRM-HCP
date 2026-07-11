import { createAsyncThunk, createSlice } from '@reduxjs/toolkit'
import { api } from '../../services/api.js'

export const fetchHcps = createAsyncThunk('crm/fetchHcps', async (query = '') => api.listHcps(query))
export const fetchHcpDetail = createAsyncThunk('crm/fetchHcpDetail', async (id) => api.getHcp(id))
export const addHcp = createAsyncThunk('crm/addHcp', async (payload) => api.createHcp(payload))
export const addInteraction = createAsyncThunk(
  'crm/addInteraction',
  async ({ hcpId, payload }) => api.createInteraction(hcpId, payload),
)
export const fetchTasks = createAsyncThunk('crm/fetchTasks', async () => api.listTasks())
export const completeTask = createAsyncThunk('crm/completeTask', async (taskId) =>
  api.updateTask(taskId, { status: 'completed' }),
)

const crmSlice = createSlice({
  name: 'crm',
  initialState: {
    hcps: [],
    selectedHcp: null,
    tasks: [],
    query: '',
    status: 'idle',
    detailStatus: 'idle',
    error: null,
  },
  reducers: {
    setQuery(state, action) {
      state.query = action.payload
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchHcps.pending, (state) => {
        state.status = 'loading'
        state.error = null
      })
      .addCase(fetchHcps.fulfilled, (state, action) => {
        state.status = 'succeeded'
        state.hcps = action.payload
        const selectedIsVisible = action.payload.some((hcp) => hcp.id === state.selectedHcp?.id)
        if ((!state.selectedHcp || !selectedIsVisible) && action.payload.length > 0) {
          state.selectedHcp = action.payload[0]
        } else if (action.payload.length === 0) {
          state.selectedHcp = null
        }
      })
      .addCase(fetchHcps.rejected, (state, action) => {
        state.status = 'failed'
        state.error = action.error.message
      })
      .addCase(fetchHcpDetail.pending, (state) => {
        state.detailStatus = 'loading'
      })
      .addCase(fetchHcpDetail.fulfilled, (state, action) => {
        state.detailStatus = 'succeeded'
        state.selectedHcp = action.payload
      })
      .addCase(fetchHcpDetail.rejected, (state, action) => {
        state.detailStatus = 'failed'
        state.error = action.error.message
      })
      .addCase(addHcp.fulfilled, (state, action) => {
        state.hcps.push(action.payload)
        state.selectedHcp = action.payload
      })
      .addCase(addInteraction.fulfilled, (state, action) => {
        if (state.selectedHcp?.id === action.payload.hcp_id) {
          state.selectedHcp.interactions = [action.payload, ...(state.selectedHcp.interactions || [])]
        }
      })
      .addCase(fetchTasks.fulfilled, (state, action) => {
        state.tasks = action.payload
      })
      .addCase(completeTask.fulfilled, (state, action) => {
        state.tasks = state.tasks.map((task) => (task.id === action.payload.id ? action.payload : task))
        if (state.selectedHcp?.tasks) {
          state.selectedHcp.tasks = state.selectedHcp.tasks.map((task) =>
            task.id === action.payload.id ? action.payload : task,
          )
        }
      })
  },
})

export const { setQuery } = crmSlice.actions
export default crmSlice.reducer
