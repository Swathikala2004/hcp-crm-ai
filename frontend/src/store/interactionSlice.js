import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import * as api from "../api/interactions";

// Async thunks
export const fetchInteractions = createAsyncThunk(
  "interaction/fetchAll",
  async (hcpId) => api.getInteractions(hcpId)
);

export const createInteraction = createAsyncThunk(
  "interaction/create",
  async (data) => api.createInteraction(data)
);

export const updateInteraction = createAsyncThunk(
  "interaction/update",
  async ({ id, data }) => api.updateInteraction(id, data)
);

export const deleteInteraction = createAsyncThunk(
  "interaction/delete",
  async (id) => {
    await api.deleteInteraction(id);
    return id;
  }
);

const interactionSlice = createSlice({
  name: "interaction",
  initialState: {
    items: [],
    current: null, // The interaction being logged/edited
    loading: false,
    error: null,
    success: null,
  },
  reducers: {
    clearError: (state) => { state.error = null; },
    clearSuccess: (state) => { state.success = null; },
    setCurrent: (state, action) => { state.current = action.payload; },
    clearCurrent: (state) => { state.current = null; },
  },
  extraReducers: (builder) => {
    builder
      // Fetch
      .addCase(fetchInteractions.pending, (state) => { state.loading = true; })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload;
      })
      .addCase(fetchInteractions.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      // Create
      .addCase(createInteraction.pending, (state) => { state.loading = true; })
      .addCase(createInteraction.fulfilled, (state, action) => {
        state.loading = false;
        state.items.unshift(action.payload);
        state.current = action.payload;
        state.success = "Interaction logged successfully!";
      })
      .addCase(createInteraction.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      // Update
      .addCase(updateInteraction.fulfilled, (state, action) => {
        const idx = state.items.findIndex((i) => i.id === action.payload.id);
        if (idx !== -1) state.items[idx] = action.payload;
        state.current = action.payload;
        state.success = "Interaction updated!";
      })
      // Delete
      .addCase(deleteInteraction.fulfilled, (state, action) => {
        state.items = state.items.filter((i) => i.id !== action.payload);
        state.success = "Interaction deleted.";
      });
  },
});

export const { clearError, clearSuccess, setCurrent, clearCurrent } = interactionSlice.actions;
export default interactionSlice.reducer;
