import { useState, useEffect, useRef } from "react";
import { useSelector, useDispatch } from "react-redux";
import { fetchHCPs, createHCP } from "../../store/hcpSlice";

export default function HCPSearch({ onSelect, aiHcpName, id = "hcp", name = "hcp" }) {
  const dispatch = useDispatch();
  const { items: hcps } = useSelector((s) => s.hcp);

  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const wrapperRef = useRef(null);

  // Close dropdown on outside click
  useEffect(() => {
    function handleClick(e) {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, []);

  // AI auto-fill
  useEffect(() => {
    if (aiHcpName && aiHcpName.length >= 2) {
      setQuery(aiHcpName);
      dispatch(fetchHCPs(aiHcpName));
    }
  }, [aiHcpName]);

  const handleSearch = (e) => {
    const val = e.target.value;
    setQuery(val);
    setOpen(true);

    if (val.length >= 2) {
      dispatch(fetchHCPs(val));
    }
  };

  const handleSelect = (hcp) => {
    setQuery(hcp.name);
    setOpen(false);
    onSelect(hcp.id);
  };

  const handleCreate = async () => {
    if (!query.trim()) return;
    const res = await dispatch(createHCP({ name: query.trim() }));
    if (res.payload) handleSelect(res.payload);
  };

  const filtered = hcps.filter((h) =>
    h.name.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <div className="hcp-search" ref={wrapperRef}>
      
      {/* ✅ ONLY INPUT (label handled by parent) */}
      <input
        id={id}
        name={name}
        type="text"
        placeholder="Search or select HCP..."
        value={query}
        onChange={handleSearch}
        onFocus={() => setOpen(true)}
        autoComplete="off"
      />

      {open && query.length >= 1 && (
        <div className="hcp-dropdown">
          {filtered.length > 0 ? (
            filtered.map((hcp) => (
              <div
                key={hcp.id}
                className="hcp-option"
                onClick={() => handleSelect(hcp)}
              >
                {hcp.name}
              </div>
            ))
          ) : (
            <div className="hcp-option" onClick={handleCreate}>
              + Add "{query}"
            </div>
          )}
        </div>
      )}
    </div>
  );
}