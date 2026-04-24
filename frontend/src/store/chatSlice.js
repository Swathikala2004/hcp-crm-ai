import { createSlice, createAsyncThunk } from "@reduxjs/toolkit";
import * as api from "../api/chat";

export const sendMessage = createAsyncThunk(
  "chat/sendMessage",
  async ({ message, interactionId }) =>
    api.sendChatMessage(message, interactionId)
);

const chatSlice = createSlice({
  name: "chat",
  initialState: {
    messages: [],
    suggestions: [],
    loading: false,
    aiInteraction: null, // 🔥 IMPORTANT
  },

  reducers: {
    clearChat: (state) => {
      state.messages = [];
      state.suggestions = [];
      state.aiInteraction = null; // 🔥 RESET
    },
  },

  extraReducers: (builder) => {
    builder
      .addCase(sendMessage.pending, (state, action) => {
        state.loading = true;

        state.messages.push({
          role: "user",
          content: action.meta.arg.message,
        });
      })

      .addCase(sendMessage.fulfilled, (state, action) => {
        state.loading = false;

        // Assistant reply
        state.messages.push({
          role: "assistant",
          content: action.payload.reply,
        });

        // Suggestions
        state.suggestions = action.payload.suggestions || [];

        // 🔥🔥🔥 THIS IS THE MAIN FIX
        state.aiInteraction = action.payload.interaction || null;
      })

      .addCase(sendMessage.rejected, (state, action) => {
        state.loading = false;

        state.messages.push({
          role: "assistant",
          content: `Error: ${action.error.message}. Please try again.`,
        });
      });
  },
});

export const { clearChat } = chatSlice.actions;
export default chatSlice.reducer;