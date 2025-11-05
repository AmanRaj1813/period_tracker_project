import React, { useEffect, useState } from "react";
import { fetchSymptoms, createSymptom } from "../services/api";
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  TextField,
  MenuItem,
  Slider,
  Button,
  Chip,
} from "@mui/material";

const symptomCategories = {
  Physical: [
    "Cramps",
    "Headache",
    "Breast tenderness",
    "Bloating",
    "Fatigue",
    "Acne",
  ],
  Emotional: [
    "Mood swings",
    "Irritability",
    "Anxiety",
    "Depression",
    "Low motivation",
  ],
  Behavioral: [
    "Appetite change",
    "Sleep disturbance",
    "Energy level",
    "Libido fluctuation",
  ],
  Menstrual: ["Flow intensity", "Duration", "Spotting"],
};

export default function SymptomLog() {
  const [symptoms, setSymptoms] = useState([]);
  const [form, setForm] = useState({
    date: "",
    category: "Physical",
    symptom_type: "Cramps",
    severity: 3,
    notes: "",
  });

  useEffect(() => {
    reload();
  }, []);
  const reload = async () => {
    try {
      const res = await fetchSymptoms();
      setSymptoms(res.data || []);
    } catch (e) {
      console.error(e);
    }
  };

  const submit = async () => {
    if (!form.date) return alert("Date required");
    try {
      await createSymptom(form);
      setForm({
        ...form,
        symptom_type: symptomCategories[form.category][0],
        notes: "",
      });
      reload();
    } catch (e) {
      console.error(e);
      alert("Failed");
    }
  };

  return (
    <Box>
      <Typography variant="h6" gutterBottom>
        Symptom Log
      </Typography>

      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={4}>
              <TextField
                type="date"
                label="Date"
                InputLabelProps={{ shrink: true }}
                fullWidth
                value={form.date}
                onChange={(e) => setForm({ ...form, date: e.target.value })}
              />
            </Grid>
            <Grid item xs={12} sm={4}>
              <TextField
                select
                label="Category"
                fullWidth
                value={form.category}
                onChange={(e) =>
                  setForm({
                    ...form,
                    category: e.target.value,
                    symptom_type: symptomCategories[e.target.value][0],
                  })
                }
              >
                {Object.keys(symptomCategories).map((cat) => (
                  <MenuItem key={cat} value={cat}>
                    {cat}
                  </MenuItem>
                ))}
              </TextField>
            </Grid>
            <Grid item xs={12} sm={4}>
              <TextField
                select
                label="Symptom"
                fullWidth
                value={form.symptom_type}
                onChange={(e) =>
                  setForm({ ...form, symptom_type: e.target.value })
                }
              >
                {symptomCategories[form.category].map((s) => (
                  <MenuItem key={s} value={s}>
                    {s}
                  </MenuItem>
                ))}
              </TextField>
            </Grid>

            <Grid item xs={12}>
              <Typography gutterBottom>Severity</Typography>
              <Slider
                value={form.severity}
                min={1}
                max={5}
                onChange={(e, val) => setForm({ ...form, severity: val })}
                valueLabelDisplay="auto"
              />
            </Grid>

            <Grid item xs={12}>
              <TextField
                label="Notes"
                fullWidth
                value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
              />
            </Grid>

            <Grid item xs={12}>
              <Button variant="contained" onClick={submit}>
                Log symptom
              </Button>
            </Grid>
          </Grid>
        </CardContent>
      </Card>

      <Grid container spacing={2}>
        {(symptoms || []).map((s) => (
          <Grid key={s.id} item xs={12} sm={6}>
            <Card>
              <CardContent>
                <Typography variant="subtitle1">
                  {s.date} — {s.symptom_type}
                </Typography>
                <Typography variant="body2">
                  {s.severity}/5 — {s.category || "—"}
                </Typography>
                <Typography variant="body2">{s.notes}</Typography>
                <Box sx={{ mt: 1 }}>
                  <Chip label={s.symptom_type} sx={{ mr: 1 }} />
                  <Chip label={s.severity + "/5"} />
                </Box>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>
    </Box>
  );
}
