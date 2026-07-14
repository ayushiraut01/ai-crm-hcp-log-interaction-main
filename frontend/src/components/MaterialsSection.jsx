import React, { useState } from "react";
import { useDispatch, useSelector } from "react-redux";
import {
  addMaterial,
  removeMaterial,
  addSample,
  removeSample,
} from "../store/interactionSlice";

export default function MaterialsSection() {
  const dispatch = useDispatch();
  const materials = useSelector((s) => s.interaction.materials);
  const samples = useSelector((s) => s.interaction.samples);
  const [materialInput, setMaterialInput] = useState("");
  const [sampleInput, setSampleInput] = useState("");

  const submitMaterial = () => {
    if (!materialInput.trim()) return;
    dispatch(addMaterial(materialInput.trim()));
    setMaterialInput("");
  };

  const submitSample = () => {
    if (!sampleInput.trim()) return;
    dispatch(addSample(sampleInput.trim()));
    setSampleInput("");
  };

  return (
    <>
      <div className="section-title">Materials Shared / Samples Distributed</div>

      <div className="subsection">
        <div className="subsection-header">
          <span>Materials Shared</span>
        </div>
        {materials.length === 0 && <div className="empty-hint">No materials added</div>}
        <div className="tag-input-row" style={{ marginBottom: 8 }}>
          {materials.map((m) => (
            <span className="tag-chip" key={m}>
              {m}
              <button type="button" onClick={() => dispatch(removeMaterial(m))}>
                ×
              </button>
            </span>
          ))}
        </div>
        <div className="inline-add">
          <input
            type="text"
            placeholder="Search/Add material..."
            value={materialInput}
            onChange={(e) => setMaterialInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), submitMaterial())}
          />
          <button type="button" className="btn" onClick={submitMaterial}>
            + Add
          </button>
        </div>
      </div>

      <div className="subsection">
        <div className="subsection-header">
          <span>Samples Distributed</span>
        </div>
        {samples.length === 0 && <div className="empty-hint">No samples added</div>}
        <div className="tag-input-row" style={{ marginBottom: 8 }}>
          {samples.map((s) => (
            <span className="tag-chip" key={s.name}>
              {s.name} × {s.quantity}
              <button type="button" onClick={() => dispatch(removeSample(s.name))}>
                ×
              </button>
            </span>
          ))}
        </div>
        <div className="inline-add">
          <input
            type="text"
            placeholder="Add sample..."
            value={sampleInput}
            onChange={(e) => setSampleInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && (e.preventDefault(), submitSample())}
          />
          <button type="button" className="btn" onClick={submitSample}>
            + Add Sample
          </button>
        </div>
      </div>
    </>
  );
}
