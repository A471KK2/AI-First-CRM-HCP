import { configureStore } from '@reduxjs/toolkit'
import assistantReducer from '../features/assistant/assistantSlice.js'
import crmReducer from '../features/crm/crmSlice.js'

export const store = configureStore({
  reducer: {
    crm: crmReducer,
    assistant: assistantReducer,
  },
})

