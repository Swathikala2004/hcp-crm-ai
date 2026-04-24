import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import * as api from "../api/hcps";

export const fetchHCPs = createAsyncThunk(
  "hcp/fetchAll",
  async (search) => api.searchHCPs(search)
);

export const createHCP = createAsyncThunk(
  "hcp/create",
  async (data) => api.createHCP(data)
);

const hcpSlice = createSlice({
  name: "hcp",
  initialState: {
    items: [],
    loading: false,
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchHCPs.pending, (state) => { state.loading = true; })
      .addCase(fetchHCPs.fulfilled, (state, action) => {
        state.loading = false;
        state.items = action.payload;
      })
      .addCase(fetchHCPs.rejected, (state) => { state.loading = false; })
      .addCase(createHCP.fulfilled, (state, action) => {
        state.items.push(action.payload);
      });
  },
});

export default hcpSlice.reducer;
