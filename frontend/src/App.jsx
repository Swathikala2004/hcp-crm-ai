import { useEffect } from "react";
import { useSelector, useDispatch } from "react-redux";
import { clearError, clearSuccess } from "./store/interactionSlice";
import { fetchHCPs } from "./store/hcpSlice";
import LogInteraction from "./components/LogInteraction/LogInteraction";

export default function App() {
  const dispatch = useDispatch();
  const { error, success } = useSelector((s) => s.interaction);

  useEffect(() => {
    dispatch(fetchHCPs());
  }, [dispatch]);

  // Auto-hide success messages
  useEffect(() => {
    if (success) {
      const timer = setTimeout(() => dispatch(clearSuccess()), 4000);
      return () => clearTimeout(timer);
    }
  }, [success, dispatch]);

  return (
    <div className="app">
      <header className="app-header">
        <h1>HCP CRM</h1>
      </header>

      {error && (
        <div className="toast toast-error">
          {error}
          <button onClick={() => dispatch(clearError())}>×</button>
        </div>
      )}
      {success && (
        <div className="toast toast-success">
          {success}
          <button onClick={() => dispatch(clearSuccess())}>×</button>
        </div>
      )}

      <LogInteraction />
    </div>
  );
}
